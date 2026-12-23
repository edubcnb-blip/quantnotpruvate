"""Independent, quota-free sports feed probe with bounded transient retries.

No credentials, book/odds APIs, predictions, or public snapshot writes.
Network access is explicit and limited to fixed ESPN scoreboard GET endpoints.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import socket
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

SPORTS = {
    "NBA": "basketball/nba", "NFL": "football/nfl",
    "NCAAB": "basketball/mens-college-basketball",
    "NCAAF": "football/college-football", "NHL": "hockey/nhl",
}
BASE = "https://site.api.espn.com/apis/site/v2/sports/"
ET = ZoneInfo("America/New_York")
MAX_RETRIES = 3
MAX_BYTES = 8 * 1024 * 1024
TIMEOUT_SECONDS = 5
RETRY_HTTP = frozenset({408, 500, 502, 503, 504})


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never follow even a provider-controlled redirect to another endpoint.
        return None


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/json", "User-Agent":"OmniQuant-ReadOnly-Health/1.0"})
    with build_opener(NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
        raw=response.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise ValueError("SIZE_LIMIT")
        return json.loads(raw)


def targets(now):
    day=now.astimezone(ET).strftime("%Y%m%d")
    result={}
    for sport,path in SPORTS.items():
        params={"dates":day,"limit":500}
        if sport in ("NCAAB","NCAAF"):
            params["groups"]=50 if sport=="NCAAB" else 80
        result[sport]=BASE+path+"/scoreboard?"+urlencode(params)
    return result


def validate(data):
    if not isinstance(data,dict) or not isinstance(data.get("events"),list):
        return {"status":"INVALID_SCHEMA"}
    ids=[]
    invalid=0
    for event in data["events"]:
        if not isinstance(event,dict):
            invalid+=1
            continue
        eid=event.get("id")
        if not isinstance(eid,(str,int)) or isinstance(eid,bool) or not str(eid).strip():
            invalid+=1
            continue
        ids.append(str(eid))
    duplicates=len(ids)-len(set(ids))
    return {"status":"DEGRADED" if invalid or duplicates else "CONNECTED",
            "events":len(data["events"]),"invalid_event_ids":invalid,"duplicate_event_ids":duplicates}


def retryable(exc):
    if isinstance(exc,HTTPError):
        return exc.code in RETRY_HTTP
    if isinstance(exc,URLError):
        # A TLS verification failure is not a transient condition to bypass.
        return not isinstance(exc.reason,ssl.SSLCertVerificationError)
    return isinstance(exc,(ConnectionError,TimeoutError,socket.timeout))


def safe_error(exc):
    # Never log provider bodies, headers, raw URLs or exception strings.
    if isinstance(exc,HTTPError):
        return f"HTTP_{exc.code}"
    return type(exc).__name__


def probe(now=None, *, live=False, fetch=fetch_json, sleeper=time.sleep):
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("timezone required")
    now=now.astimezone(timezone.utc)
    report={"schema":1,"observed_utc":now.isoformat(),"mode":"READ_ONLY",
            "provider":"ESPN public scoreboard","paid_calls":0,"llm_calls":0,
            "free_calls":0,"retries":0,"max_retries":MAX_RETRIES,"feeds":{}}
    if not live:
        report["status"]="PLAN_ONLY"
        report["planned_sports"]=list(SPORTS)
        return report
    if not 0<=now.astimezone(ET).hour<4:
        report["status"]="OUTSIDE_MAINTENANCE_WINDOW"
        return report
    provider_guard=None
    for sport,url in targets(now).items():
        if provider_guard:
            report["feeds"][sport]={"status":"SKIPPED_PROVIDER_GUARD","reason":provider_guard,"attempts":0}
            continue
        attempts=0
        while True:
            attempts+=1
            report["free_calls"]+=1
            try:
                result=validate(fetch(url))
            except (HTTPError,URLError,OSError,ValueError,UnicodeError,RecursionError) as exc:
                if attempts==1 and report["retries"]<MAX_RETRIES and retryable(exc):
                    report["retries"]+=1
                    sleeper(.2)
                    continue
                result={"status":"UNAVAILABLE","reason":safe_error(exc)}
                if isinstance(exc,HTTPError) and exc.code in (401,403,429):
                    provider_guard=safe_error(exc)
            report["feeds"][sport]={**result,"attempts":attempts}
            break
    connected=sum(f["status"]=="CONNECTED" for f in report["feeds"].values())
    report["connected"]=connected
    report["status"]="OK" if connected==len(SPORTS) else "DEGRADED" if connected else "BLOCKED"
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live",action="store_true",help="perform bounded free reads during 00:00–04:00 Eastern")
    args=parser.parse_args()
    report=probe(live=args.live)
    print(json.dumps(report,separators=(",",":"),allow_nan=False))


if __name__=="__main__":
    main()
