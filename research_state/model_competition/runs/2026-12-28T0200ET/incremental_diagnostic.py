#!/usr/bin/env python3
"""Append-only Dec27→Dec28 diagnostic comparison on exact archived source identities.
Requires trusted SHA-pinned replay outputs, never trains, queries prices or mutates input.
"""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta
from error_diagnostic import stat,paired
OLD_MODEL="60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338"
OLD_REPLAY="f7abdad5f5df34a74780d057c8cdc70c0162504a74c2dc1380cbbaf63ef6d4a1"
NEW_REPLAY="3ac94dbef0328135a4d61d90ae640d1e16c38e1a2c2f32842550175aef818872"
OLD_SOURCE="50398bca5f1b834b57c81382ceb4219c21fedec68e891a74e871c11b6bb2a9ef"
NEW_SOURCE="b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362"
def read(p,expected):
    b=Path(p).read_bytes()
    if hashlib.sha256(b).hexdigest()!=expected:raise ValueError("Hash mismatch: "+p)
    return json.loads(b)
def key(r): return r["sport"],str(r["event_id"]),r["start_utc"]
def idx(rows):
    x={key(r):r for r in rows}
    if len(x)!=len(rows):raise ValueError("Duplicate exact event identity")
    return x
def substat(rows):
    return {"metrics":stat(rows),"by_sport":{s:stat([r for r in rows if r["sport"]==s]) for s in ("NBA","NFL","NHL","NCAAB","NCAAF")}}
def stamps(r):
    p,o,c,t,s=(datetime.fromisoformat(r[k]) if r.get(k) else None for k in ("prediction_utc","observed_utc","lock_confirmed_utc","cutoff_utc","start_utc"))
    return p and o and c and t and s and p<=o<=c<=t<=s-timedelta(hours=1)
def main():
    oldp,newp,oldo,newo=sys.argv[1:]
    old,new=read(oldp,OLD_REPLAY), read(newp,NEW_REPLAY)
    oldsrc,newsrc=read(oldo,OLD_SOURCE),read(newo,NEW_SOURCE)
    assert old["source_hashes"][0]==new["source_hashes"][0]==OLD_MODEL
    assert old["source_hashes"][1]==OLD_SOURCE and new["source_hashes"][1]==NEW_SOURCE
    result={"previous_replay_sha256":OLD_REPLAY,"current_replay_sha256":NEW_REPLAY,"cohorts":{},
            "raw_status_changes":{},"unresolved_schedule_identity_originals":[],
            "strict_competition_count":0,"timely_raw":[],
            "limitation":"Newly eligible diagnostic records only; not paired Champion-Challenger or time-verified published performance. Never pool overlapping days."}
    newrows={}
    for kind,rawname in (("original","results"),("locked","locked_results")):
        a,b=(idx(c["cohorts"][kind]["records"]) for c in (old,new))
        same=set(a)&set(b);added=sorted(set(b)-set(a));removed=sorted(set(a)-set(b))
        changes=[k for k in sorted(same) if (a[k]["p"],a[k]["y"])!=(b[k]["p"],b[k]["y"])]
        newrows[kind]=[b[k] for k in added]
        result["cohorts"][kind]={"previous":len(a),"current":len(b),"unchanged":len(same)-len(changes),
            "added":len(added),"removed":len(removed),"changed_p_or_y_count":len(changes),
            "added_results":substat(newrows[kind]),"removed_results":substat([a[k] for k in removed])}
        a,b=(idx(d[rawname]) for d in (oldsrc,newsrc))
        c=Counter("{}→{}".format(a[k]["result"],b[k]["result"]) for k in a.keys()&b.keys() if a[k]["result"]!=b[k]["result"])
        result["raw_status_changes"][kind]=dict(c)
    result["newly_added_same_event_diagnostic"]=paired(newrows["original"],newrows["locked"])
    for r in newsrc["results"]:
        if r.get("grading_reason")=="FINAL_SCHEDULE_IDENTITY_UNVERIFIED":
            result["unresolved_schedule_identity_originals"].append({"sport":r["sport"],"event_id":r["event_id"],"start_utc":r["start_utc"],"previous_result":(r.get("previous_grade") or {}).get("result")})
    eligible_keys=set(idx(new["cohorts"]["locked"]["records"]))
    for r in newsrc["locked_results"]:
        if stamps(r):
            result["timely_raw"].append({k:r.get(k) for k in ["sport","event_id","start_utc","prediction_utc","observed_utc","lock_confirmed_utc","cutoff_utc","publication_verified","result"]}|{"diagnostically_eligible":key(r) in eligible_keys})
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
