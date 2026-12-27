"""Bounded scheduler recovery using a short-lived repository workflow token.
No credentials in output, no paid odds calls, no changes to model or picks.
"""
import argparse
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from persist_run_evidence import ET, SOURCES, time_value, verify

# Preventive target shared with external-recovery.mjs; archive freshness stays 45m.
MAX_AGE=timedelta(minutes=25)
COOLDOWN=timedelta(minutes=30)
ACTIVE={"queued","in_progress","requested","waiting","pending"}

def fresh(stamp, now):
    return bool(stamp and timedelta(0)<=now-stamp<=MAX_AGE)

def assess(root, now):
    root=Path(root)
    problems=[]
    required=("outcomes","totals","sports","reports")
    sources={}
    for name in required:
        file,field,_=SOURCES[name]
        try:
            raw=(root/"public"/file).read_bytes()
            doc=json.loads(raw)
            stamp=time_value(doc.get(field))
            sources[name]=hashlib.sha256(raw).hexdigest()
            if not fresh(stamp,now): problems.append(name+"_STALE")
            if doc.get("mode")!="TRACK_ONLY": problems.append(name+"_MODE_INVALID")
        except (OSError,ValueError,TypeError,AttributeError):
            problems.append(name+"_MISSING")
    # Find the latest receipt across ET midnight, independent of GitHub cache.
    days=[now.astimezone(ET).date(),now.astimezone(ET).date()-timedelta(days=1)]
    candidates=[]
    for day in days:
        for path in (root/"research_state"/"backend_runs"/day.isoformat()).glob("*.json"):
            try:
                record=json.loads(path.read_text())
                stamp=time_value(record.get("captured_utc"))
                if stamp is not None and stamp<=now: candidates.append((stamp,path))
            except (OSError,ValueError,TypeError,AttributeError):
                continue
    if not candidates:
        problems.append("RECEIPT_MISSING")
    else:
        stamp,path=max(candidates)
        try:
            record=verify(root,path)
            if not fresh(stamp,now): problems.append("RECEIPT_STALE")
            if record.get("status")!="RECORDED": problems.append("RECEIPT_PARTIAL")
            for slot in record.get("report_slots",[]):
                scheduled=time_value(slot.get("scheduled_utc"))
                if slot.get("status") in ("PENDING","AWAITING_SOURCE") and scheduled and scheduled<=now:
                    problems.append("REPORT_SLOT_DUE")
                    break
            for name,digest in sources.items():
                if record.get("sources",{}).get(name,{}).get("source_sha256")!=digest:
                    problems.append(name+"_NOT_ARCHIVED")
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            problems.append("RECEIPT_INVALID")
    return problems

def decision(problems,runs,now):
    if not problems: return "HEALTHY"
    if not isinstance(runs,list): raise ValueError("Invalid GitHub run list")
    if any(r.get("status") in ACTIVE for r in runs): return "BACKEND_ALREADY_ACTIVE"
    for run in runs:
        if run.get("event")=="workflow_dispatch":
            stamp=time_value(run.get("created_at"))
            if stamp is None or stamp>now or now-stamp<COOLDOWN: return "RECOVERY_COOLDOWN"
    return "DISPATCH_FREE_ONLY"

def api(method,path,body=None):
    base=os.environ["GITHUB_API_URL"].rstrip("/")
    token=os.environ["GH_TOKEN"]
    request=Request(base+path,method=method,data=json.dumps(body).encode() if body else None,
                    headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
                             "X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json"})
    with urlopen(request,timeout=20) as response:
        raw=response.read()
        return json.loads(raw) if raw else None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default=".")
    parser.add_argument("--guard",action="store_true")
    args=parser.parse_args()
    now=datetime.now(timezone.utc)
    problems=assess(args.root,now)
    if args.guard:
        # Called inside the same concurrency group after checking out current main.
        print("true" if problems else "false")
        return
    repo=os.environ["GITHUB_REPOSITORY"]
    path="/repos/"+repo+"/actions/workflows/main.yml"
    try:
        if not problems:
            action="HEALTHY"
        else:
            runs=api("GET",path+"/runs?branch=main&per_page=30")["workflow_runs"]
            action=decision(problems,runs,now)
            if action=="DISPATCH_FREE_ONLY":
                api("POST",path+"/dispatches",{"ref":"main","inputs":{"recovery_only":"true"}})
        print(json.dumps({"watchdog_utc":now.isoformat(),"action":action,"problems":problems}))
    except (OSError,HTTPError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({"watchdog_utc":now.isoformat(),"action":"FAILED","error_type":type(exc).__name__,"http_status":getattr(exc,"code",None),"problems":problems}))
        raise SystemExit(1)

if __name__=="__main__":
    main()
