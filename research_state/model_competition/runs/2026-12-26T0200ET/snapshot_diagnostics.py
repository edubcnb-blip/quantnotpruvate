#!/usr/bin/env python3
"""Immutable two-snapshot comparison and lock/capture diagnostics. No network, model fit, or production changes."""
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
import hashlib, json, sys
from pathlib import Path
EXPECTED={"previous":"2ac69e1a926d39800bc349abde892164d292cbe6328a849e7c2d8899def75995","current":"b8d3173fd4397a818dea132b860500d6be2b5ce220e9778e61b7727719266dfb","finals":"e1a9f6d622efec9b1f54f4c131b014d404d29155ac68ff9491a0d462a52ec4b1"}
def load(path,kind):
    data=Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!=EXPECTED[kind]: raise ValueError(f"Wrong {kind} source digest")
    return json.loads(data)
def dt(s):
    try:
        x=datetime.fromisoformat(s.replace("Z","+00:00"))
        if x.utcoffset() is None: return None
        return x.astimezone(timezone.utc)
    except (AttributeError,ValueError): return None
def key(x): return (x["sport"],str(x["event_id"]),dt(x["start_utc"]))
def loc(x): return (x["sport"],str(x["event_id"]))
def index(rows):
    ans={key(r):r for r in rows}
    if len(ans)!=len(rows): raise ValueError("Duplicate event identity")
    return ans
def compare(old,new,finals):
    a,b=index(old),index(new)
    changed=[]; grade_changes=[]
    for k in sorted(a.keys()&b.keys()):
        x,y=a[k],b[k]
        if x.get("raw_home_probability")!=y.get("raw_home_probability") or x.get("raw_away_probability")!=y.get("raw_away_probability"): changed.append(k[1])
        if x.get("result") in {"CORRECT","INCORRECT"} and y.get("result")=="PENDING":
            fs=finals[loc(y)]
            shift_matches=[{"minutes":(dt(f["start_utc"])-dt(y["start_utc"])).total_seconds()/60,"sides":"exact" if (f.get("home"),f.get("away"))==(y.get("home"),y.get("away")) else "reversed" if (f.get("away"),f.get("home"))==(y.get("home"),y.get("away")) else "different"} for f in fs if dt(f["start_utc"]) and dt(y["start_utc"]) and f.get("state")=="post"]
            grade_changes.append({"sport":y["sport"],"event_id":y["event_id"],"prior_grade":x["result"],"current_grade":y["result"],"reason":y.get("grading_reason"),"final_schedule_shift_matches":shift_matches})
    return {"previous":len(a),"current":len(b),"new":len(b.keys()-a.keys()),"removed":len(a.keys()-b.keys()),"overlapping_probability_changes":len(changed),"new_grade_counts":dict(Counter(b[k].get("result") for k in b.keys()-a.keys())),"former_decided_now_pending":len(grade_changes),"pending_shift_details":grade_changes}
def lock_stats(rows):
    c=Counter()
    for r in rows:
        st,pr,ob,co,cf=map(dt,[r.get("start_utc"),r.get("prediction_utc"),r.get("observed_utc"),r.get("cutoff_utc"),r.get("lock_confirmed_utc")])
        c["total"]+=1
        c["before_recorded_cutoff"]+=bool(pr and ob and co and pr<=ob<=co)
        c["before_actual_t60"]+=bool(pr and ob and st and pr<=ob<=st-timedelta(hours=1))
        c["current_t60_capture_policy"]+=bool(st and co and co==st-timedelta(hours=1))
        c["timely_confirmed"]+=bool(st and pr and ob and co and cf and pr<=ob<=cf<=co and cf<=st-timedelta(hours=1))
        c["late_confirmed"]+=bool(cf and co and cf>co)
        c["missing_confirmation"]+=cf is None
        c["confirmed_after_game_start"]+=bool(cf and st and cf>st)
        c["publication_verified"]+=r.get("publication_verified") is True
    return dict(c)
def main():
    old=load(sys.argv[1],"previous"); cur=load(sys.argv[2],"current"); finals=load(sys.argv[3],"finals")
    groups=defaultdict(list)
    for g in finals["games"]:groups[loc(g)].append(g)
    quotes={k for r in cur["locked_results"]+cur["results"] for k in r if any(t in k.lower() for t in ("odds","price","quote","decimal","bookmaker","stake"))}
    out={"hashes":EXPECTED,"snapshot_generated_utc":cur["generated_utc"],"model_source_latest_utc":cur["model_source_latest_utc"],"forecast_status":{s:dict(Counter(f"{r.get('status')}:{r.get('reason')}" for r in cur["predictions"] if r.get("sport")==s)) for s in sorted({r["sport"] for r in cur["predictions"]})},"forecast_rows":len(cur["predictions"]),"header_forecast_count":cur["prediction_count"],"lock_raw_counts":lock_stats(cur["locked_results"]),"odds_related_result_field_names":sorted(quotes),"original_comparison":compare(old["results"],cur["results"],groups),"locked_comparison":compare(old["locked_results"],cur["locked_results"],groups),"warning":"Diagnostic archival snapshots only; no independent market price/official final or point-in-time feature lineage; cannot assign promotion scores."}
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__":main()
