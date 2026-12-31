#!/usr/bin/env python3
"""Read-only audit of changed snapshot lock timestamps and previously quarantined grades."""
import argparse, collections, datetime as dt, hashlib, json
from pathlib import Path

def load(path):
    b=Path(path).read_bytes()
    return json.loads(b),hashlib.sha256(b).hexdigest()
def stamp(value):
    if not value:return None
    x=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
    if x.tzinfo is None: raise ValueError("naive timestamp")
    return x.astimezone(dt.timezone.utc)
def key(r):return (r["sport"],str(r["event_id"]),stamp(r["start_utc"]))
def audit(data):
    rows=data["locked_results"]
    out={"records":len(rows),"confirmation_labels":dict(collections.Counter(str(r.get("lock_confirmation_status")) for r in rows)),
         "publication_flags":dict(collections.Counter(str(r.get("publication_verified")) for r in rows)), "timely_timestamps":[]}
    out["confirmed_after_start"]=0
    for r in rows:
        start,pred,obs,cut,conf=[stamp(r.get(k)) for k in ("start_utc","prediction_utc","observed_utc","cutoff_utc","lock_confirmed_utc")]
        if start and conf and conf>start:out["confirmed_after_start"]+=1
        if all((start,pred,obs,cut,conf)) and pred<=obs<=conf<=cut and conf<=start-dt.timedelta(hours=1):
            out["timely_timestamps"].append({"sport":r["sport"],"event_id":str(r["event_id"]),"start_utc":r["start_utc"],
                 "prediction_utc":r["prediction_utc"],"observed_utc":r["observed_utc"],"confirmation_utc":r["lock_confirmed_utc"],
                 "recorded_cutoff_utc":r["cutoff_utc"],"seconds_before_actual_cutoff":(start-dt.timedelta(hours=1)-conf).total_seconds(),
                 "publication_verified":r.get("publication_verified"),"result":r.get("result"),"model_sha256":r.get("model_sha256")})
    out["timestamp_timely_count"]=len(out["timely_timestamps"])
    out["timely_and_publication_verified"]=sum(r["publication_verified"] is True for r in out["timely_timestamps"])
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("previous");ap.add_argument("current");ap.add_argument("prior_regressions")
    args=ap.parse_args();prior,prior_sha=load(args.previous);current,sha=load(args.current);reg,reg_sha=load(args.prior_regressions)
    assert prior.get("model_sha256")==current.get("model_sha256")
    quarantined={}
    for group,record in reg["diagnosis"].items():
        index={key(r):r for r in current[group]}
        assert len(index)==len(current[group])
        status=collections.Counter()
        for q in record["regressions"]:
            r=index.get((q["sport"],str(q["event_id"]),stamp(q["prior_schedule_utc"])))
            status[r.get("result") if r else "MISSING"]+=1
        quarantined[group]={"prior_quarantine_rows":len(record["regressions"]),"current_status":dict(status)}
    print(json.dumps({"source_sha256":{"previous":prior_sha,"current":sha,"prior_quarantine_report":reg_sha},
      "previous":audit(prior),"current":audit(current),"prior_quarantines":quarantined,
      "qualification_note":"Timestamp validity is not immutable publication/training/odds/paired competition certification. No grade reconstruction."},indent=2,sort_keys=True))
if __name__=="__main__":main()
