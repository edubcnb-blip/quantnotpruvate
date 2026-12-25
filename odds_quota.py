"""Persistent server-side odds cache and conservative quota guard.
Only provider responses are cached; credentials are never persisted.
"""
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

DAILY_LIMIT = {"props": 6, "totals": 8}
RESERVE = 15
CACHE_SECONDS = 12 * 3600
CATALOG_SECONDS = 15 * 60

class CachedResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status
        self.ok = status == 200
        self.headers = {}
    def json(self):
        return self.payload

class QuotaSession:
    def __init__(self, session, bucket, *, root="backend_state", now=None, final_verification=False):
        self.session = session
        self.bucket = bucket
        self.path = Path(root) / ("odds_" + bucket + "_cache.json")
        self.now = now or datetime.now(timezone.utc)
        from verification_policy import verification_limit, ET
        self.final_verification = final_verification
        self.limit = verification_limit(self.now,bucket) if final_verification else DAILY_LIMIT[bucket]
        self.day = self.now.astimezone(ET).date().isoformat()
        self.clock = self.now.timestamp()
        cap=DAILY_LIMIT[bucket]
        try:
            self.state=json.loads(self.path.read_text())
            if not isinstance(self.state,dict):
                raise ValueError("invalid quota state")
            spent=self.state.get("spent")
            day=self.state.get("day")
            if type(spent) is not int or spent<0 or not isinstance(day,str):
                raise ValueError("invalid quota counter")
            datetime.fromisoformat(day)
            remaining=self.state.get("remaining")
            if remaining is not None and (type(remaining) is not int or remaining<0):
                raise ValueError("invalid provider balance")
            cache=self.state.get("cache",{})
            if not isinstance(cache,dict):
                raise ValueError("invalid cache")
            valid={}
            for k,v in cache.items():
                if not isinstance(v,dict) or "payload" not in v:
                    raise ValueError("malformed cached response")
                t,ttl=v.get("time"),v.get("ttl",CACHE_SECONDS)
                if (type(t) not in (int,float) or type(ttl) not in (int,float)
                    or not math.isfinite(t) or not math.isfinite(ttl) or ttl<=0
                    or t>self.clock):
                    raise ValueError("invalid cache timestamp")
                if self.clock-t<ttl:
                    valid[k]=v
            self.state["cache"]=valid
            if self.state.get("day_policy")!="ET_V1":
                # Legacy totals used UTC. Never issue a new budget on an ambiguous
                # migration boundary; retain same-day reservations, conservatively
                # exhaust the new day's budget if UTC and ET ledger dates disagree.
                self.state["spent"]=spent if day==self.day else cap
            elif day<self.day:
                self.state["spent"]=0
            elif day>self.day:
                raise ValueError("future quota date")
        except FileNotFoundError:
            self.state={"spent":0,"cache":{}}
        except (OSError,ValueError,TypeError,OverflowError):
            self.state={"spent":cap,"cache":{}}
        self.state.update(day=self.day,day_policy="ET_V1")
        self.last_guard = None
        self.upstream_requests = 0
        self.cache_hits = 0

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, separators=(",", ":")))
        tmp.replace(self.path)

    def cache_key(self, url, params):
        safe = {k:params[k] for k in ("regions","markets","oddsFormat") if k in params}
        return hashlib.sha256(json.dumps([url,safe],sort_keys=True).encode()).hexdigest()

    def cached(self, url, params):
        entry = self.state["cache"].get(self.cache_key(url, params))
        if entry:
            self.cache_hits += 1
            return CachedResponse(entry["payload"])
        return None

    def health(self):
        return {"daily_credit_limit": DAILY_LIMIT[self.bucket], "verification_window_limit":self.limit,
                "verification_policy":"FREE_FIRST_REPORT_WINDOWS" if self.final_verification else "STANDARD", "daily_credits_reserved": self.state["spent"],
                "provider_credits_remaining": self.state.get("remaining"), "last_guard_reason": self.last_guard,
                "cache_hits": self.cache_hits, "upstream_requests": self.upstream_requests}

    def get(self, url, *, params=None, headers=None, timeout=15, live=False):
        params = params or {}
        # Only documented nonsecret request fields enter cache identity.
        safe = {k:params[k] for k in ("regions","markets","oddsFormat") if k in params}
        cache_key = hashlib.sha256(json.dumps([url,safe, "live"],sort_keys=True).encode()).hexdigest() if live else self.cache_key(url, params)
        entry = self.state["cache"].get(cache_key)
        cached = CachedResponse(entry["payload"]) if live and entry and self.clock-entry["time"]<60 else (None if live else self.cached(url, params))
        # Old catalog entries had a 12h TTL; never trust them past the new TTL.
        if cached and (url.endswith("/odds") or (self.final_verification and not self.limit) or self.clock - self.state["cache"][cache_key]["time"] < CATALOG_SECONDS):
            refresh=False
            if self.bucket=="totals" and self.final_verification and not live and url.endswith("/odds"):
                from verification_policy import verification_epoch
                epoch=verification_epoch(self.now,self.bucket)
                # At most one refresh of a cached market in a later existing window,
                # only when >=30 min old. Reserve/check the same daily cap below.
                refresh=bool(epoch and entry and entry["time"]<epoch.timestamp() and self.clock-entry["time"]>=1800)
            if not refresh:
                return cached
            self.cache_hits-=1
        if self.final_verification and not self.limit:
            self.last_guard = "OUTSIDE_VERIFICATION_WINDOW"
            return CachedResponse({"status":"VERIFICATION_WINDOW_CLOSED"}, 460)
        paid = url.rstrip("/").endswith("/odds")
        cost = len(set(safe.get("markets","").split(","))) * len(set(safe.get("regions","us").split(","))) if paid else 0
        remaining = self.state.get("remaining")
        if cost and (self.state["spent"] + cost > self.limit or
            (remaining is not None and remaining < cost + RESERVE)):
            self.last_guard = "DAILY_BUDGET" if self.state["spent"] + cost > self.limit else "PROVIDER_RESERVE"
            return CachedResponse({"status":"QUOTA_GUARD", "reason":self.last_guard}, 460)
        if cost:
            # Reserve maximum cost before the request, even if it times out.
            self.state["spent"] += cost
            self.save()
        self.upstream_requests += 1
        response = self.session.get(url, params=params, headers=headers, timeout=timeout)
        try:
            self.state["remaining"] = int(response.headers["x-requests-remaining"])
        except (TypeError, ValueError, KeyError):
            pass
        if response.ok:
            if cost:
                try:
                    actual = int(response.headers["x-requests-last"])
                    if 0 <= actual <= cost:
                        self.state["spent"] -= cost - actual
                except (TypeError, ValueError, KeyError):
                    pass
            payload = response.json()
            ttl = 60 if live else CACHE_SECONDS if (not paid and self.final_verification) or (paid and isinstance(payload, dict) and payload.get("bookmakers")) else CATALOG_SECONDS
            self.state["cache"][cache_key] = {"time":self.clock,"ttl":ttl,"payload":payload}
        self.save()
        return response

    def close(self):
        self.session.close()
