"""Persistent server-side odds cache and conservative quota guard.
Only provider responses are cached; credentials are never persisted.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

DAILY_LIMIT = {"props": 6, "totals": 8}
RESERVE = 15
CACHE_SECONDS = 12 * 3600

class CachedResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status
        self.ok = status == 200
        self.headers = {}
    def json(self):
        return self.payload

class QuotaSession:
    def __init__(self, session, bucket, *, root="backend_state", now=None):
        self.session = session
        self.bucket = bucket
        self.path = Path(root) / ("odds_" + bucket + "_cache.json")
        self.now = now or datetime.now(timezone.utc)
        self.day = self.now.date().isoformat()
        self.clock = self.now.timestamp()
        try:
            self.state = json.loads(self.path.read_text())
            if not isinstance(self.state, dict):
                raise ValueError()
        except FileNotFoundError:
            self.state = {}
        except (OSError, ValueError):
            # A damaged cache is not permission to spend again.
            self.state = {"day": self.day, "spent": DAILY_LIMIT[bucket]}
        if self.state.get("day") != self.day:
            self.state.update(day=self.day, spent=0)
        self.state["cache"] = {k:v for k,v in self.state.get("cache", {}).items()
            if self.clock - v["time"] < CACHE_SECONDS}

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, separators=(",", ":")))
        tmp.replace(self.path)

    def get(self, url, *, params=None, headers=None, timeout=15):
        params = params or {}
        # Only documented nonsecret request fields enter cache identity.
        safe = {k:params[k] for k in ("regions","markets","oddsFormat") if k in params}
        cache_key = hashlib.sha256(json.dumps([url,safe],sort_keys=True).encode()).hexdigest()
        cached = self.state["cache"].get(cache_key)
        if cached:
            return CachedResponse(cached["payload"])
        paid = url.rstrip("/").endswith("/odds")
        cost = len(set(safe.get("markets","").split(","))) * len(set(safe.get("regions","us").split(","))) if paid else 0
        remaining = self.state.get("remaining")
        if cost and (self.state["spent"] + cost > DAILY_LIMIT[self.bucket] or
            (remaining is not None and remaining < cost + RESERVE)):
            return CachedResponse({"status":"QUOTA_GUARD"}, 460)
        if cost:
            # Reserve maximum cost before the request, even if it times out.
            self.state["spent"] += cost
            self.save()
        response = self.session.get(url, params=params, headers=headers, timeout=timeout)
        try:
            self.state["remaining"] = int(response.headers["x-requests-remaining"])
        except (TypeError, ValueError, KeyError):
            pass
        if response.ok:
            payload = response.json()
            self.state["cache"][cache_key] = {"time":self.clock,"payload":payload}
        self.save()
        return response

    def close(self):
        self.session.close()
