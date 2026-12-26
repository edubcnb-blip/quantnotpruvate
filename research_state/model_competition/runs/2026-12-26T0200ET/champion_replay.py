"""Offline replay of a trusted, hash-pinned frozen repository model and recorded features.

Usage: python champion_replay.py models.zip outcome_predictions.json historical_results.json
Writes only JSON to stdout. Does not fit models, fetch data, place wagers, or mutate inputs.
The archive is diagnostic-only: capture/feature/settlement lineage is incomplete.
"""
import sys, json, hashlib, io, zipfile, math, warnings
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
import joblib

MODEL_SHA="60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338"
SOURCE_SHA="b8d3173fd4397a818dea132b860500d6be2b5ce220e9778e61b7727719266dfb"
FINALS_SHA="e1a9f6d622efec9b1f54f4c131b014d404d29155ac68ff9491a0d462a52ec4b1"
FEATURES=["hw","aw","hm","am","hd","md","hn","an"]
PRIMARY={"NBA":"LR","NFL":"RF","NHL":"RF","NCAAB":"RF","NCAAF":"RF"}
EPS=1e-7
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stamp(s):
    if not isinstance(s,str): return None
    try:
        d=datetime.fromisoformat(s.replace("Z","+00:00"))
        return d.astimezone(timezone.utc) if d.utcoffset() is not None else None
    except (ValueError,TypeError): return None
def event(r):
    t=stamp(r.get("start_utc"))
    return (str(r.get("sport")),str(r.get("event_id")),t.isoformat() if t else None)
def valid_number(n): return isinstance(n,(int,float)) and not isinstance(n,bool) and math.isfinite(n)
def exact_sides(a,b): return all(a.get(k) and a.get(k)==b.get(k) for k in ("home","away"))
def unique_index(rows):
    d=defaultdict(list)
    for r in rows: d[event(r)].append(r)
    return {k:v[0] for k,v in d.items() if len(v)==1}, sum(len(v) for v in d.values() if len(v)>1)
def raw_metrics(rows):
    if not rows: return None
    p=np.array([r["p"] for r in rows]); y=np.array([r["y"] for r in rows])
    q=np.clip(p,EPS,1-EPS); bins=np.minimum((p*10).astype(int),9)
    loss=-(y*np.log(q)+(1-y)*np.log1p(-q))
    brier=(p-y)**2
    ac=np.where(p==.5,.5,(p>.5)==(y==1)).astype(float)
    bin_rows=[]
    for i in range(10):
        ix=bins==i
        bin_rows.append({"bin":i,"n":int(ix.sum()),"mean_p":float(p[ix].mean()) if ix.any() else None,"observed":float(y[ix].mean()) if ix.any() else None})
    ece=sum(r["n"]/len(p)*abs(r["mean_p"]-r["observed"]) for r in bin_rows if r["n"])
    return {"n":len(rows),"utc_days":len(set(r["day"] for r in rows)),"log_loss":float(loss.mean()),"brier":float(brier.mean()),"accuracy":float(ac.mean()),"ece_10":float(ece),"no_calls":int((p==.5).sum()),"bins":bin_rows}
def bootstrap(rows):
    # Descriptive only, day block percentile intervals, never a paired CI.
    m=raw_metrics(rows)
    if not m or m["utc_days"]<2:return None
    d=defaultdict(list)
    for r in rows:d[r["day"]].append(r)
    days=sorted(d)
    # For additive metrics, day aggregates allow exact block weighting by event count.
    g=[]
    for day in days:
        r=raw_metrics(d[day]);g.append([r["n"],r["n"]*r["log_loss"],r["n"]*r["brier"],r["n"]*r["accuracy"]])
    g=np.asarray(g);rng=np.random.default_rng(20261224)
    blocks=g[rng.integers(0,len(days),(10000,len(days)))].sum(axis=1)
    vals=blocks[:,1:]/blocks[:,0,None]
    return {k:[float(x) for x in np.percentile(vals[:,i],[2.5,97.5])] for i,k in enumerate(("log_loss","brier","accuracy"))}
def main():
    model_path,source_path,finals_path=sys.argv[1:]
    actual_hashes=[digest(x) for x in (model_path,source_path,finals_path)]
    if actual_hashes!=[MODEL_SHA,SOURCE_SHA,FINALS_SHA]: raise SystemExit("Pinned bytes do not match; no evaluation.")
    src=json.load(open(source_path));finals=json.load(open(finals_path))
    if (src.get("model_version"),src.get("model_sha256"),src.get("mode"))!=("v1.6_raw",MODEL_SHA,"TRACK_ONLY"):raise SystemExit("Model identity mismatch")
    z=zipfile.ZipFile(model_path);models={}
    for sport,algo in PRIMARY.items():
        names=[n for n in z.namelist() if Path(n).name==f"{sport}_{algo}.joblib"]
        if len(names)!=1:raise SystemExit("Model missing")
        with warnings.catch_warnings():
            warnings.simplefilter("error"); b=joblib.load(io.BytesIO(z.read(names[0])))
        if list(b["features"])!=FEATURES or set(b["model"].classes_)!={0,1}:raise SystemExit("Feature contract mismatch")
        models[sport]=b["model"]
    source_latest=stamp(src.get("model_source_latest_utc"))
    if not source_latest:raise SystemExit("Missing archive source cutoff")
    source_floor=source_latest+timedelta(hours=24)
    orig,orig_dups=unique_index(src["results"])
    lock,lock_dups=unique_index(src["locked_results"])
    history,history_dups=unique_index(finals["games"])
    result={"study":"champion_frozen_recorded_feature_replay","version":"v1.6_raw","source_hashes":actual_hashes,"snapshot_generated_utc":src["generated_utc"],"source_latest_utc":source_latest.isoformat(),"archive_training_lineage_certified":False,"archive_original_rows":len(src["results"]),"archive_locked_rows":len(src["locked_results"]),"historical_finals":len(finals["games"]),"duplicate_rows":{"original":orig_dups,"locked":lock_dups,"historical":history_dups},"replay":{},"cohorts":{},"official_finals_source":"Pinned repository ESPN final scoreboard records; not independently re-fetched."}
    cohorts={}
    for name,idx in (("original",orig),("locked",lock)):
        excluded=Counter();replay_groups=defaultdict(list)
        for k,r in idx.items():
            start=stamp(r.get("start_utc"));pred=stamp(r.get("prediction_utc"));sport=r.get("sport")
            if sport not in models or r.get("model")!=PRIMARY[sport] or (r.get("model_version"),r.get("model_sha256"))!=("v1.6_raw",MODEL_SHA):
                excluded["model_identity"]+=1;continue
            p=r.get("raw_home_probability");q=r.get("raw_away_probability")
            nums=[r.get(x) for x in ("home_win_pct","away_win_pct","home_avg_margin","away_avg_margin","home_sample","away_sample")]
            if not all(valid_number(n) for n in [p,q,*nums]) or not 0<=p<=1 or abs(p+q-1)>1e-10 or min(nums[-2:])<3 or r.get("status")!="RESEARCH_FORECAST":
                excluded["invalid_or_unavailable_probability_features"]+=1;continue
            if not pred or not start or pred>=start or pred<=source_floor:
                excluded["timestamp_or_source_embargo"]+=1;continue
            h,a,hm,am,hn,an=nums
            f=[h,a,hm,am,h-a,hm-am,hn,an]
            replay_groups[sport].append((k,r,f,p))
        replay_ok={};maxerr=0.;mismatch=0
        for sport,rows in replay_groups.items():
            m=models[sport]; x=pd.DataFrame([row[2] for row in rows],columns=FEATURES)
            ps=m.predict_proba(x)[:,list(m.classes_).index(1)]
            for (k,r,f,p),rp in zip(rows,ps):
                err=abs(float(rp)-p);maxerr=max(maxerr,err)
                if err>1e-10:mismatch+=1
                else:replay_ok[k]=r
        result["replay"][name]={"replayed":sum(len(v) for v in replay_groups.values()),"matching_probability_1e_10":len(replay_ok),"mismatch":mismatch,"max_abs_error":maxerr,"excluded_from_replay":dict(excluded)}
        exclusions=Counter();accepted=[];strict=[]
        for k,r in replay_ok.items():
            if r.get("result") not in ("CORRECT","INCORRECT"):
                exclusions["not_graded_binary"]+=1;continue
            g=history.get(k);o=orig.get(k)
            if not g or not o or g.get("state")!="post" or not exact_sides(r,g) or not exact_sides(r,o) or o.get("final_identity_verified") is not True:
                exclusions["unverified_matched_final_identity_or_absent"]+=1;continue
            keys=("home_score","away_score");scores=[g.get(x) for x in keys];rscore=[r.get("final_home_score"),r.get("final_away_score")];oscore=[o.get("final_home_score"),o.get("final_away_score")]
            if not all(valid_number(n) and n>=0 for n in scores) or scores!=rscore or scores!=oscore or scores[0]==scores[1]:
                exclusions["score_mismatch_or_tie"]+=1;continue
            # When IDs exist in capture, the final verification must agree.
            ids=[r.get("home_id"),r.get("away_id")]
            if any(i is not None for i in ids) and ([str(i) for i in ids]!=[str(o.get("final_home_id")),str(o.get("final_away_id"))]):
                exclusions["stable_team_id_mismatch"]+=1;continue
            start=stamp(r["start_utc"]);pred=stamp(r["prediction_utc"])
            y=int(scores[0]>scores[1]);p=r["raw_home_probability"]
            winner=r["home"] if y==1 else r["away"]
            if r.get("actual_winner")!=winner or (r.get("result")=="CORRECT")!=(r.get("predicted_winner")==winner):
                exclusions["recorded_grade_disagreement"]+=1;continue
            # Primary diagnostic is eligible timestamped locked capture; original forecasts are separate.
            if name=="locked":
                obs=stamp(r.get("observed_utc"));cut=stamp(r.get("cutoff_utc"))
                if not obs or not cut or cut!=start-timedelta(hours=1) or not (start-timedelta(hours=4)<=obs<=cut and pred<=obs):
                    exclusions["outside_current_capture_window_or_policy"]+=1;continue
                confirm=stamp(r.get("lock_confirmed_utc"))
                if confirm and pred<=obs<=confirm<=cut:
                    strict.append(k)
            accepted.append({"sport":r["sport"],"event_id":r["event_id"],"start_utc":r["start_utc"],"day":start.date().isoformat(),"p":p,"y":y})
        accepted.sort(key=lambda x:(x["start_utc"],x["sport"],x["event_id"]))
        cohorts[name]=accepted
        by_sport={s:{"metrics":raw_metrics([r for r in accepted if r["sport"]==s]),"day_block_ci95":bootstrap([r for r in accepted if r["sport"]==s])} for s in PRIMARY}
        by_day={day:raw_metrics([r for r in accepted if r["day"]==day]) for day in sorted(set(r["day"] for r in accepted))}
        result["cohorts"][name]={"description":"Archived feature replay, verified exact schedule/name/score against repository final records; diagnostic only." if name=="original" else "Archived eligible T-4h to T-1h observed locked captures with exact schedule/name/score match; actual timely confirmation may be absent.","excluded_after_replay":dict(exclusions),"metrics":raw_metrics(accepted),"day_block_ci95":bootstrap(accepted),"by_sport":by_sport,"by_day":by_day,"timely_lock_confirmation_count":len(strict) if name=="locked" else None,"verified_strict_competition_count":0,"records":accepted}
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
