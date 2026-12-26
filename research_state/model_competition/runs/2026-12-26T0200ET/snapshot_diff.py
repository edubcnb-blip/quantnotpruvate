#!/usr/bin/env python3
"""Compare immutable repository snapshots. Read-only; NEVER writes/repairs model or grades.
Usage: python snapshot_diff.py PREVIOUS_OUTCOMES CURRENT_OUTCOMES CURRENT_FINALS
"""
import argparse, collections, datetime, hashlib, json
from pathlib import Path

def stamp(x):
    value=datetime.datetime.fromisoformat(str(x).replace("Z","+00:00"))
    if value.tzinfo is None:
        raise ValueError("naive timestamp")
    return value.astimezone(datetime.timezone.utc)

def key(x):
    return (x["sport"],str(x["event_id"]),stamp(x["start_utc"]).isoformat())
def load(path):
    data=Path(path).read_bytes()
    return json.loads(data),hashlib.sha256(data).hexdigest()
def unique(rows):
    result={}
    for r in rows:
        k=key(r)
        if k in result:
            raise ValueError("duplicate event identity: "+str(k))
        result[k]=r
    return result
def audit(previous,current,finals):
    # Exact schedule required. Event-ID-only matches are diagnostic and never scored.
    exact=unique(finals["games"])
    by_id=collections.defaultdict(list)
    for k,r in exact.items():
        by_id[k[:2]].append(r)
    result={}
    for group in ("results","locked_results"):
        old,new=unique(previous[group]),unique(current[group]); overlap=old.keys()&new.keys()
        added=new.keys()-old.keys(); removed=old.keys()-new.keys()
        change=collections.Counter()
        regressions=[]
        for k in sorted(overlap):
            before,after=old[k].get("result"),new[k].get("result")
            if before!=after: change[f"{before}->{after}"]+=1
            if before not in ("CORRECT","INCORRECT") or after!="PENDING":
                continue
            candidates=by_id.get(k[:2],[])
            f=candidates[0] if len(candidates)==1 else None
            delta=(stamp(f["start_utc"])-stamp(k[2])).total_seconds()/60 if f else None
            regressions.append({"sport":k[0],"event_id":k[1],"prior_schedule_utc":k[2],"previous_result":before,
                "current_result":after,"grading_reason":new[k].get("grading_reason"),
                "current_final_start_utc":f.get("start_utc") if f else None,"shift_minutes":delta,
                "exact_final_match_present":k in exact,
                "same_id_final_rows":len(candidates),
                "current_final_same_names":bool(f and f.get("home")==new[k].get("home") and f.get("away")==new[k].get("away"))})
        result[group]={"prior_records":len(old),"current_records":len(new),"common":len(overlap),
            "new_records":len(added),"removed_records":len(removed),
            "new_result_counts":dict(collections.Counter(str(new[k].get("result")) for k in added)),
            "common_probability_changes":sum(any(old[k].get(x)!=new[k].get(x) for x in ("raw_home_probability","raw_away_probability")) for k in overlap),
            "status_transitions":dict(change),"prior_decided_now_pending":len(regressions),"regressions":regressions}
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("previous"); p.add_argument("current"); p.add_argument("finals")
    a=p.parse_args()
    previous,prev_sha=load(a.previous); current,cur_sha=load(a.current); finals,final_sha=load(a.finals)
    if previous.get("model_sha256")!=current.get("model_sha256"):
        raise ValueError("different model hashes; cannot interpret snapshot overlap as same frozen model")
    print(json.dumps({"model_sha256":current.get("model_sha256"),"previous_source_sha256":prev_sha,
      "current_source_sha256":cur_sha,"current_finals_sha256":final_sha,"previous_generated_utc":previous.get("generated_utc"),
      "current_generated_utc":current.get("generated_utc"),"diagnosis":audit(previous,current,finals)},indent=2,sort_keys=True))
