"""Fail-closed actual Eastern window and prior-attempt guard for the overnight jobs."""
import json
import os
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
ACTIVE = {"queued","in_progress","requested","waiting","pending"}

def stamp(v):
    if not isinstance(v,str):
        return None
    try:
        t=datetime.fromisoformat(v.replace("Z","+00:00"))
        return t if t.tzinfo is not None else None
    except ValueError:
        return None

def decide(now, current_id, runs, ref):
    local=now.astimezone(ET)
    if ref!="refs/heads/main" or local.hour!=2:
        return "OUTSIDE_WINDOW"
    if not isinstance(runs,list) or not isinstance(current_id,int):
        return "INVALID_METADATA"
    seen=False
    for r in runs:
        if not isinstance(r,dict) or type(r.get("id")) is not int:
            return "INVALID_METADATA"
        if r["id"]==current_id:
            seen=True
            continue
        # Later queued runs must not block the current attempt. Earlier
        # actual 02:xx starts or requests block duplicate model work.
        if r["id"]>current_id:
            continue
        created=stamp(r.get("created_at"))
        started=stamp(r.get("run_started_at"))
        if created is None:
            return "INVALID_METADATA"
        times=[t.astimezone(ET) for t in (created,started) if t is not None]
        if any(t.date()==local.date() and t.hour==2 for t in times):
            return "ALREADY_ATTEMPTED"
        if r.get("status") in ACTIVE:
            return "EARLIER_ACTIVE"
    return "ALLOW" if seen else "CURRENT_RUN_NOT_VISIBLE"

def main():
    now=datetime.now(timezone.utc)
    ref=os.environ.get("GITHUB_REF","")
    if ref!="refs/heads/main" or now.astimezone(ET).hour!=2:
        result="OUTSIDE_WINDOW"
    else:
        try:
            url=os.environ["GITHUB_API_URL"]+"/repos/"+os.environ["GITHUB_REPOSITORY"]+"/actions/workflows/overnight-backtest.yml/runs?branch=main&per_page=30"
            req=Request(url,headers={"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Accept":"application/vnd.github+json"})
            with urlopen(req,timeout=8) as response:
                raw=response.read(2*1024*1024+1)
            if len(raw)>2*1024*1024:
                raise ValueError("response too large")
            result=decide(now,int(os.environ["GITHUB_RUN_ID"]),json.loads(raw)["workflow_runs"],ref)
        except (OSError,KeyError,TypeError,ValueError):
            result="METADATA_UNAVAILABLE"
    with open(os.environ["GITHUB_OUTPUT"],"a") as output:
        output.write("run_backtest="+("true" if result=="ALLOW" else "false")+"\n")
        output.write("window_status="+result+"\n")
    print("OVERNIGHT_WINDOW_STATUS",result)
    # Missing metadata is actionable, not a green skipped training run.
    if result in {"METADATA_UNAVAILABLE","INVALID_METADATA","CURRENT_RUN_NOT_VISIBLE"}:
        raise SystemExit(1)

if __name__=="__main__":
    main()
