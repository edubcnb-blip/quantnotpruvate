#!/usr/bin/env python3
"""Read-only independent frozen Champion replay/QA, Jan 1. No model fit, provider access or writes."""
import argparse, hashlib, io, json, math, warnings, zipfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
import joblib

EXPECTED={'outcome_predictions.json': 'ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146', 'historical_results.json': 'f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde', 'models.zip': '60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338', 'expanded_stats.json': '2e37e9f73cc034398b14d6c74c86ef35e0242249a8ad7ce2ef03b8710465128f'}
FEATURES=["hw","aw","hm","am","hd","md","hn","an"]
SPECS={"NBA":"LR","NFL":"RF","NHL":"RF","NCAAB":"RF","NCAAF":"RF"}
WEIGHTS={"log_loss":25,"brier":20,"roi":20,"accuracy":15,"calibration":10,"drawdown":10}
def digest(b): return hashlib.sha256(b).hexdigest()
def gitsha(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\x00"+b).hexdigest()
def dt(v):
    try:
        d=datetime.fromisoformat(v.replace("Z","+00:00"))
        return d.astimezone(timezone.utc) if d.tzinfo else None
    except (AttributeError,ValueError,TypeError):return None
def key(r):return (r.get("sport"),str(r.get("event_id")),dt(r.get("start_utc")))
def num(v):return type(v) in (int,float) and math.isfinite(v)
def index(rows):
    counts=Counter(key(r) for r in rows)
    return {key(r):r for r in rows if counts[key(r)]==1},sum(n for n in counts.values() if n>1)
def metrics(rows):
    if not rows:return None
    a=np.array([x[1] for x in rows],float); y=np.array([x[2] for x in rows],float)
    p=np.clip(a,1e-7,1-1e-7); correct=np.where(a==.5,.5,(a>.5)==(y==1))
    bins=np.minimum((10*a).astype(int),9); ece=sum(float((bins==i).sum())/len(rows)*abs(a[bins==i].mean()-y[bins==i].mean()) for i in range(10) if (bins==i).any())
    return {"n":len(rows),"utc_days":len({x[0][2].date() for x in rows}),"log_loss":float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p))),"brier":float(np.mean((a-y)**2)),"accuracy":float(np.mean(correct)),"ece_10":float(ece),"no_calls":int(sum(a==.5)),"correct":float(correct.sum())}
def block_ci(rows):
    d=defaultdict(list)
    for x in rows:d[x[0][2].date()].append(x)
    if len(d)<2:return None
    summary=[]
    for day in sorted(d):
        m=metrics(d[day]); summary.append([m["n"],*[m["n"]*m[k] for k in ("log_loss","brier","accuracy")]])
    a=np.asarray(summary); z=a[np.random.default_rng(20261224).integers(0,len(a),(10000,len(a)))].sum(1)
    return {k:list(map(float,np.percentile(z[:,i+1]/z[:,0],[2.5,97.5]))) for i,k in enumerate(("log_loss","brier","accuracy"))}
def score(m,gates):
    # Protocol gate checked first. Never normalize missing or unmatched metrics.
    if not gates or not all(gates.values()) or any(k not in m or not num(m[k]) for k in WEIGHTS):return None
    clip=lambda x:min(100.,max(0.,x))
    z={"log_loss":clip(100-50*m["log_loss"]/math.log(2)),"brier":clip(100-50*m["brier"]/.25),"roi":clip(50+500*m["roi"]),"accuracy":clip(100*m["accuracy"]),"calibration":clip(100*(1-m["calibration"]/.2)),"drawdown":clip(100*(1-m["drawdown"]/.2))}
    return {"normalized":z,"total":sum(WEIGHTS[k]*z[k]/100 for k in WEIGHTS)}
def main(p):
    raw={f:(p/f).read_bytes() for f in EXPECTED}; hashes={f:digest(b) for f,b in raw.items()}
    assert hashes==EXPECTED,"Pinned source hash disagreement"
    j=json.loads(raw["outcome_predictions.json"]); h=json.loads(raw["historical_results.json"])
    assert (j["model_version"],j["model_sha256"],j["mode"])==("v1.6_raw",EXPECTED["models.zip"],"TRACK_ONLY")
    z=zipfile.ZipFile(io.BytesIO(raw["models.zip"])); models={}
    for sp,kind in SPECS.items():
        names=[n for n in z.namelist() if Path(n).name==f"{sp}_{kind}.joblib"]; assert len(names)==1
        with warnings.catch_warnings():
            warnings.simplefilter("error"); obj=joblib.load(io.BytesIO(z.read(names[0])))
        assert list(obj["features"])==FEATURES and list(obj["model"].classes_)==[0,1]
        models[sp]=obj["model"]
    orig,od=index(j["results"]); locked,ld=index(j["locked_results"]); finals,fd=index(h["games"])
    floor=dt(j["model_source_latest_utc"])+timedelta(hours=24)
    cohort={}; records={}; timestamp_timely_details=[]
    for name,idx in (("original",orig),("locked",locked)):
        skip=Counter(); replayed=[]; errors=[]; xgroups=defaultdict(list)
        for k,r in idx.items():
            sp,eid,start=k; pred=dt(r.get("prediction_utc"))
            if sp not in models or r.get("model")!=SPECS[sp] or r.get("model_version")!="v1.6_raw" or r.get("model_sha256")!=EXPECTED["models.zip"]:skip["model_identity"]+=1;continue
            v=[r.get(c) for c in ("home_win_pct","away_win_pct","home_avg_margin","away_avg_margin","home_sample","away_sample")]; p0=r.get("raw_home_probability");q0=r.get("raw_away_probability")
            if not all(num(a) for a in v+[p0,q0]) or not 0<=p0<=1 or abs(p0+q0-1)>1e-10 or min(v[-2:])<3 or r.get("status")!="RESEARCH_FORECAST":skip["invalid_features_or_probability"]+=1;continue
            if not pred or not start or not floor<pred<start:skip["invalid_timestamp_or_source_embargo"]+=1;continue
            hw,aw,hm,am,hn,an=v; xgroups[sp].append((k,r,[hw,aw,hm,am,hw-aw,hm-am,hn,an]))
        for sp,group in xgroups.items():
            probs=models[sp].predict_proba(pd.DataFrame([g[2] for g in group],columns=FEATURES))[:,1]
            for (k,r,v),prob in zip(group,probs):
                err=abs(float(prob)-r["raw_home_probability"]); errors.append(err)
                if err<=1e-10:replayed.append((k,r))
        exclusions=Counter(); a=[]; timely=0; matched_ids=0
        for k,r in replayed:
            g=finals.get(k);o=orig.get(k)
            if r.get("result") not in ("CORRECT","INCORRECT"):exclusions["not_graded_binary"]+=1;continue
            if not g or not o or g.get("state")!="post" or not all(r.get(s) and r.get(s)==g.get(s)==o.get(s) for s in ("home","away")) or o.get("final_identity_verified") is not True:exclusions["unverified_or_absent_final"]+=1;continue
            hs,aws=g.get("home_score"),g.get("away_score")
            if not all(num(v) and v>=0 for v in (hs,aws)) or hs==aws or any(t.get("final_home_score")!=hs or t.get("final_away_score")!=aws for t in (r,o)):exclusions["score_mismatch_or_tie"]+=1;continue
            if any(r.get(s) is not None for s in ("home_id","away_id")) and any(str(r.get(s))!=str(o.get("final_"+s)) for s in ("home_id","away_id")):exclusions["stable_id_mismatch"]+=1;continue
            y=int(hs>aws); winner=r["home"] if y==1 else r["away"]
            if r.get("actual_winner")!=winner or (r["result"]=="CORRECT")!=(r.get("predicted_winner")==winner):exclusions["grade_disagreement"]+=1;continue
            if name=="locked":
                obs=dt(r.get("observed_utc"));cut=dt(r.get("cutoff_utc"));pred=dt(r.get("prediction_utc"));start=k[2]
                if not obs or cut!=start-timedelta(hours=1) or not start-timedelta(hours=4)<=obs<=cut or pred>obs:exclusions["outside_current_capture_window_or_policy"]+=1;continue
                conf=dt(r.get("lock_confirmed_utc"))
                timestamp_timely=bool(conf and pred<=obs<=conf<=cut)
                timely+=int(timestamp_timely)
                if timestamp_timely:
                    timestamp_timely_details.append({"sport":k[0],"event_id":k[1],"start_utc":start.isoformat(),"prediction_utc":pred.isoformat(),"observed_utc":obs.isoformat(),"lock_confirmed_utc":conf.isoformat(),"cutoff_utc":cut.isoformat(),"lock_confirmation_status":r.get("lock_confirmation_status"),"publication_verified":r.get("publication_verified"),"result":r.get("result")})
            matched_ids+=int(all(r.get(s) and g.get(s) and str(r[s])==str(g[s]) for s in ("home_id","away_id")))
            a.append((k,r["raw_home_probability"],y))
        records[name]={k:(p,y) for k,p,y in a}
        cohort[name]={"replayed":len(errors),"exact_matches_1e_10":len(replayed),"max_abs_error":max(errors,default=None),"excluded_before_replay":dict(skip),"excluded_after_replay":dict(exclusions),"aggregate_diagnostic":metrics(a),"block_ci95":block_ci(a),"by_sport":{sp:{"metrics":metrics([x for x in a if x[0][0]==sp]),"block_ci95":block_ci([x for x in a if x[0][0]==sp])} for sp in SPECS},"timely_confirmation_count":timely if name=="locked" else None,"capture_and_final_team_ids_both_present_match":matched_ids}
    shared=sorted(set(records["original"])&set(records["locked"]),key=str)
    p0=[];p1=[];delta_by_day=defaultdict(list)
    for k in shared:
        a,y=records["original"][k];b,y1=records["locked"][k];assert y==y1
        p0.append((k,a,y));p1.append((k,b,y))
        ca=.5 if a==.5 else int((a>.5)==bool(y));cb=.5 if b==.5 else int((b>.5)==bool(y));delta_by_day[k[2].date()].append(cb-ca)
    days=sorted(delta_by_day);blocks=np.asarray([[len(delta_by_day[d]),sum(delta_by_day[d])] for d in days],float);b=blocks[np.random.default_rng(20261224).integers(0,len(days),(10000,len(days)))].sum(1) if len(days)>1 else None
    g={"frozen_challenger":False,"matched_forecasts":False,"source_training_lineage":False,"timely_immutable_capture":False,"verified_paired_moneyline_and_settlement":False,"per_sport_minimums":False}
    return {"source_sha256":hashes,"git_blob_sha1":{f:gitsha(b) for f,b in raw.items()},"source_data":{"generated_utc":j["generated_utc"],"prediction_count":j["prediction_count"],"prediction_rows":len(j["predictions"]),"active_by_sport":dict(Counter(r["sport"] for r in j["predictions"] if r.get("status")=="RESEARCH_FORECAST")),"original_rows":len(j["results"]),"locked_rows":len(j["locked_results"]),"final_rows":len(h["games"]),"duplicates":{"original":od,"locked":ld,"finals":fd},"incumbent_certified":j["production_certified"],"calibrated":j["calibrated"],"model_source_cutoff":j["model_source_latest_utc"],"historical_actual_lock_confirmation_status":dict(Counter(str(r.get("lock_confirmation_status")) for r in j["locked_results"])),"published_verified_lock_flags":dict(Counter(str(r.get("publication_verified")) for r in j["locked_results"])),"quote_fields_in_locked":sorted({k for r in j["locked_results"] for k in r if any(s in k.lower() for s in ("price","odds","quote","moneyline"))})},"cohorts":cohort,"same_event_original_vs_locked":{"original":metrics(p0),"locked":metrics(p1),"accuracy_delta":metrics(p1)["accuracy"]-metrics(p0)["accuracy"],"day_block_ci95":list(map(float,np.percentile(b[:,1]/b[:,0],[2.5,97.5]))) if b is not None else None},"timestamp_timely_diagnostic_locks":timestamp_timely_details,"timestamp_timely_and_publication_verified_count":sum(x["publication_verified"] is True for x in timestamp_timely_details),"strict_competition_gates":g,"strict_paired_games":0,"normalized_score":score({},g)}
def selftest():
    perfect={"log_loss":0,"brier":0,"roi":.1,"accuracy":1,"calibration":0,"drawdown":0}
    neutral={"log_loss":math.log(2),"brier":.25,"roi":0,"accuracy":.5,"calibration":.1,"drawdown":.1}
    assert sum(WEIGHTS.values())==100
    assert score(perfect,{"all":True})["total"]==100
    assert score(neutral,{"all":True})["total"]==50
    assert score(neutral,{"all":False}) is None
    assert score({},{"all":True}) is None
    assert score({**neutral,"roi":None},{"all":True}) is None
    assert score({**neutral,"roi":float("nan")},{"all":True}) is None
    assert score({**neutral,"roi":20},{"all":True})["normalized"]["roi"]==100
    assert score({**neutral,"drawdown":1},{"all":True})["normalized"]["drawdown"]==0
    return 9
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input_dir",type=Path);ns=p.parse_args()
    report=main(ns.input_dir);report["normalization_unit_tests_passed"]=selftest();print(json.dumps(report,indent=2,allow_nan=False))
