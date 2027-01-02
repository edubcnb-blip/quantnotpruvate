"""One bounded read of the public endpoint for genuine pending early-seal proof.
Never changes locks, grades, predictions, credentials, or provider quota.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from datetime import datetime,timedelta,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from pick_locks import key,stamp,eligible,EARLY_SEAL_MINUTES,MAX_SEAL_CANDIDATE_AGE
from persist_run_evidence import ET,write_once

URL="https://omniquant.edubcnb.workers.dev/outcome_predictions.json"
MAX_BYTES=32*1024*1024
FIELDS=("sport","event_id","start_utc","home","away","predicted_winner","raw_home_probability",
        "raw_away_probability","model_sha256","prediction_utc","observed_utc","cutoff_utc",
        "lock_confirmed_utc","effective_cutoff_utc","seal_reason","lock_confirmation_status",
        "precutoff_observation_verified","locked")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def fingerprint(row):
    return digest(json.dumps([row.get(f) for f in FIELDS],separators=(",",":"),allow_nan=False).encode())

def candidates(doc,now):
    result={}
    for k,r in doc.get("pick_ledger",{}).items():
        try:
            cutoff=stamp(r["cutoff_utc"]); observed=stamp(r["observed_utc"]); confirmed=stamp(r["lock_confirmed_utc"])
            if (k==key(r) and r.get("locked") is True and r.get("lock_confirmation_status")=="ON_TIME"
                and r.get("seal_reason")=="PRE_CUTOFF_PERSISTED_CANDIDATE"
                and r.get("precutoff_observation_verified") is True
                and stamp(r["effective_cutoff_utc"])==cutoff==stamp(r["start_utc"])-timedelta(minutes=60)
                and cutoff-timedelta(minutes=EARLY_SEAL_MINUTES)<=confirmed<=now<=cutoff
                and stamp(r["prediction_utc"])<=observed<=confirmed
                and confirmed-observed<=MAX_SEAL_CANDIDATE_AGE and eligible(r,observed)):
                result[k]=r
        except (KeyError,TypeError,ValueError,AttributeError):
            continue
    return result

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def fetch_public():
    request=Request(URL,headers={"Accept":"application/json","Cache-Control":"no-cache","User-Agent":"OmniQuant-LockObserver/1"})
    with build_opener(NoRedirect()).open(request,timeout=5) as response:
        return response.read(MAX_BYTES+1),response.headers.get("X-OmniQuant-Source","")

def capture(doc,local_bytes,commit,*,clock=lambda:datetime.now(timezone.utc),fetch=fetch_public):
    if doc.get("mode")!="TRACK_ONLY" or doc.get("scope")!="TEAM_OUTCOME_RESEARCH" or doc.get("lock_policy")!=1:
        return None
    start=clock(); pending=candidates(doc,start)
    if not pending:
        return None
    proof={"schema_version":1,"scope":"PUBLIC_RESEARCH_ONLY","source_commit":commit,
           "local_snapshot_sha256":digest(local_bytes),"endpoint":URL,"request_started_utc":start.isoformat()}
    served={}; raw=None; source=""; error=None
    try:
        raw,source=fetch()
        if len(raw)>MAX_BYTES or source not in ("github-main","newer-deployed-snapshot"):
            raise ValueError("unverified source")
        data=json.loads(raw)
        if data.get("mode")!="TRACK_ONLY" or data.get("scope")!="TEAM_OUTCOME_RESEARCH" or data.get("lock_policy")!=1:
            raise ValueError("unverified scope")
        served=data["pick_ledger"]
        if not isinstance(served,dict):
            raise ValueError("invalid ledger")
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        error="SOURCE_UNVERIFIED"
    end=clock()
    proof.update(response_observed_utc=end.isoformat(),served_snapshot_sha256=digest(raw) if raw is not None and len(raw)<=MAX_BYTES else None,
                 source=source if source in ("github-main","newer-deployed-snapshot") else "UNVERIFIED",rows=[])
    for k,r in pending.items():
        expected=fingerprint(r)
        actual=None
        try:
            if isinstance(served.get(k),dict):
                actual=fingerprint(served[k])
        except (TypeError,ValueError):
            pass
        if end<start or end>stamp(r["cutoff_utc"]): status="OBSERVATION_OUTSIDE_DEADLINE"
        elif error: status=error
        elif expected!=actual: status="LOCK_NOT_CONFIRMED_AT_ENDPOINT"
        else: status="VERIFIED_SERVED_BEFORE_CUTOFF"
        proof["rows"].append({"event_key":k,"cutoff_utc":r["cutoff_utc"],"expected_fingerprint":expected,
                              "served_fingerprint":actual,"status":status})
    return proof

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default=".")
    parser.add_argument("--commit",required=True)
    args=parser.parse_args()
    run=os.environ["GITHUB_RUN_ID"]; attempt=os.environ["GITHUB_RUN_ATTEMPT"]
    if not run.isdigit() or not attempt.isdigit() or not re.fullmatch(r"[a-f0-9]{40}",args.commit):
        raise ValueError("Invalid evidence identity")
    root=Path(args.root)
    raw=(root/"public/outcome_predictions.json").read_bytes()
    doc=json.loads(raw)
    proof=capture(doc,raw,args.commit)
    if proof is None:
        print("LOCK_PUBLICATION_OBSERVATION NO_ELIGIBLE_EARLY_LOCKS")
        return
    day=stamp(proof["request_started_utc"]).astimezone(ET).date().isoformat()
    proof.update(run_id=run,attempt=attempt)
    path=root/"research_state/lock_publication"/day/(run+"."+attempt+".json")
    write_once(path,json.dumps(proof,sort_keys=True,indent=2).encode()+b"\n")
    verified=sum(r["status"]=="VERIFIED_SERVED_BEFORE_CUTOFF" for r in proof["rows"])
    print("LOCK_PUBLICATION_OBSERVATION",str(path),f"verified={verified}/{len(proof['rows'])}")

if __name__=="__main__": main()
