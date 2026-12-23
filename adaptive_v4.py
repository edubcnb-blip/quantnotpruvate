"""OmniQuant v4 champion/challenger and reviewed production routing.

Train on the overnight schedule, capture actual pre-cutoff paired forecasts
from the existing backend. No market access; selection requires explicit review.
"""
import argparse
import hashlib
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
import joblib
import numpy as np
import pandas as pd
from scipy.special import ndtr
from audit_advanced import examples, lr, gb, hist_tree, tuned_tree, recency_lr, fit_margin, probability_fit
from audit_history import merged_history, SPORT_PATHS
from audit_context import load as load_context
from audit_boxscores import load as load_boxes
from audit_metrics import metrics, paired_interval
from outcome_engine import history_frame, utc, aligned_final
from pregame_context import matches

VERSION="adaptive_v4_shadow_1"
LEAD=pd.Timedelta(hours=1)
WINDOW=pd.Timedelta(hours=4)
MAX_AGE=pd.Timedelta(hours=48)
MIN_GAMES=200
MIN_DAYS=20


def atomic_json(path,payload):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp"); tmp.write_text(json.dumps(payload,allow_nan=False)); tmp.replace(path)


def normalized(history):
    raw={(str(r["sport"]),str(r["event_id"])):r for r in history}
    out=history_frame(history).to_dict("records")
    for r in out:
        src=raw[(str(r["sport"]),str(r["event_id"]))]
        r.update(season=src.get("season"),neutral_site=src.get("neutral_site"))
    return out


def train(history,now,evidence=(),boxes=None,include_torch=False):
    now=utc(now); history=normalized(history); package={"version":VERSION,"trained_utc":now.isoformat(),"sports":{}}
    for sport in SPORT_PATHS:
        rows=examples([r for r in history if r["sport"]==sport],now,evidence,boxes)
        if len(rows)<80 or len({r["actual"] for r in rows})<2: continue
        x=np.array([r["x"] for r in rows]); y=np.array([r["actual"] for r in rows])
        dates=pd.DatetimeIndex([r["date"] for r in rows]); margin=np.array([r["margin"] for r in rows])
        models={"LR":lr(x,y),"GB":gb(x,y),"HIST_GB":hist_tree(x,y)}
        configs={}
        for kind in ("RF","GB"):
            fitted=tuned_tree(x,y,dates,kind)
            if fitted is not None:
                models[kind+"_TUNED"],configs[kind]=fitted
        recent=recency_lr(x,y,dates)
        if recent is not None: models["LR_RECENCY"],configs["half_life"]=recent
        fitted_margin=fit_margin(x,margin,dates)
        torch=None
        if include_torch:
            from audit_torch import fit_export
            result=fit_export(x,y,dates)
            if result is not None: torch,configs["torch"]=result
        package["sports"][sport]=dict(models=models,margin=fitted_margin,torch=torch,configs=configs,
            training_games=len(rows),training_latest=dates.max().isoformat())
    return package


def predict_components(model,target):
    x=np.array([target["x"]])
    out={"ELO":target["elo"],"GLICKO":target["uncertainty_elo"]}
    for key,m in model["models"].items():
        if m is not None: out[key]=float(m.predict_proba(x)[0,1])
    if model["margin"] is not None:
        m,bias,sd=model["margin"]; out["MARGIN"]=float(ndtr((m.predict(x)[0]+bias)/sd))
    if model["torch"] is not None:
        from audit_torch import predict_export
        out["TORCH"]=float(predict_export(model["torch"],x)[0])
    if not out or not all(np.isfinite(v) and 0<=v<=1 for v in out.values()):
        return {}
    return {k:float(v) for k,v in out.items()}


def weights(prior,keys):
    grouped=defaultdict(list)
    for r in prior:
        if r.get("sport") and r.get("event_id"):
            grouped[(r["sport"],str(r["event_id"]))].append(r)
    prior=[v[0] for v in grouped.values() if all(r==v[0] for r in v)]
    equal={k:1/len(keys) for k in keys}
    matched=[r for r in prior if r.get("actual") in (0,1) and all(k in r.get("components",{}) for k in keys)]
    if len(matched)<100:return equal
    raw={k:1/(.05+np.mean([(r["components"][k]-r["actual"])**2 for r in matched])) for k in keys}
    shrink=len(matched)/(len(matched)+200)
    return {k:float((1-shrink)*equal[k]+shrink*raw[k]/sum(raw.values())) for k in keys}


def key(r):
    return (r["sport"],str(r["event_id"]),utc(r["start_utc"]).isoformat(),VERSION)


def grade(ledger,history,now):
    actuals={(r["sport"],str(r["event_id"])):r for r in normalized(history)}
    for r in ledger:
        a=actuals.get((r["sport"],str(r["event_id"])))
        if not a or a["date"]>=now or utc(r["start_utc"])!=a["date"]: continue
        aligned=aligned_final(r,a)
        if aligned is None: continue
        h,away,*_=aligned
        r.update(actual=None if h==away else int(h>away),grade="TIE" if h==away else "GRADED",
                 final_home_score=h,final_away_score=away,graded_utc=r.get("graded_utc",now.isoformat()))
    return ledger


def score(ledger):
    report={}
    for sport in SPORT_PATHS:
        # One immutable capture per sport/event; an event reschedule is not a
        # second independent game. Conflicting records block review, not merely
        # shrink the reported sample. Do not mutate the original ledger.
        unique={}
        conflicts=set()
        duplicates=0
        for r in ledger:
            if r.get("sport")!=sport:
                continue
            event=str(r.get("event_id") or "")
            if not event or pd.isna(utc(r.get("start_utc"))):
                conflicts.add(event)
                continue
            previous=unique.get(event)
            if previous is None:
                unique[event]=r
            elif previous==r:
                duplicates+=1
            else:
                conflicts.add(event)
        captures=[r for event,r in unique.items() if event not in conflicts]
        rows=[r for r in captures if r.get("grade")=="GRADED"]
        cohorts=defaultdict(list)
        for r in rows:
            if "adaptive" in r:
                # Different component sets and champion model versions cannot be silently pooled.
                cohorts[(r["model_set"],r["champion_sha"])].append(r)
        groups=[]
        for (models,champion),matched in cohorts.items():
            data=[dict(r,date=r["start_utc"]) for r in matched]
            # Fixed first qualifying cohort (minimum games and days); do not repeatedly peek at the same test.
            data=sorted(data,key=lambda r:(r["start_utc"],r["event_id"]))
            distinct=set(); n=None
            for i,r in enumerate(data):
                distinct.add(utc(r["start_utc"]).floor("D"))
                if i+1>=MIN_GAMES and len(distinct)>=MIN_DAYS:
                    n=i+1; break
            sample=data[:n] if n is not None else data
            base=metrics(sample,"champion"); candidate=metrics(sample,"adaptive")
            ci=paired_interval(sample,"champion","adaptive")
            final_time=utc(sample[-1]["start_utc"]) if sample else None
            coverage_rows=[r for r in captures if r.get("champion_sha")==champion and final_time is not None and utc(sample[0]["start_utc"])<=utc(r["start_utc"])<=final_time]
            coverage=len(sample)/len(coverage_rows) if coverage_rows else 0.
            passed=bool(not conflicts and n is not None and coverage>=.9 and ci["ci95"] and ci["ci95"][1]<0 and candidate["brier"]<=base["brier"])
            groups.append(dict(model_set=models,champion_sha=champion,graded=len(data),fixed_cohort_size=n,
                coverage=coverage,champion=base,challenger=candidate,paired=ci,
                equal=metrics(sample,"equal"),calibrated=metrics([r for r in sample if "calibrated" in r],"calibrated"),eligible_for_review=passed,
                status="ELIGIBLE_FOR_REVIEW" if passed else "KEEP_CHAMPION"))
        report[sport]=dict(graded_champion=len(rows),paired=sum(len(x) for x in cohorts.values()),cohorts=groups,duplicate_rows=duplicates,conflicting_events=len(conflicts))
    return report


def capture(upcoming,history,outcomes,now,package,ledger,evidence=(),boxes=None,package_sha=None):
    now=utc(now); ledger=grade(ledger,history,now); existing={key(r) for r in ledger}
    valid=package and package.get("version")==VERSION and not pd.isna(utc(package.get("trained_utc"))) and pd.Timedelta(0)<=now-utc(package["trained_utc"])<=MAX_AGE
    hist=normalized(history); raw={ (g["sport"],str(g["event_id"])):g for g in upcoming}
    for sport in SPORT_PATHS:
        targets=[]
        for r in outcomes.get("predictions",[]):
            if r["sport"]!=sport or r.get("status")!="RESEARCH_FORECAST" or r.get("locked"):continue
            start=utc(r["start_utc"]); stamp=utc(r.get("prediction_utc")); observed=utc(r.get("observed_utc"))
            if not (LEAD<=start-now<=WINDOW and not pd.isna(stamp) and not pd.isna(observed) and stamp<=observed<=now and now-stamp<=pd.Timedelta(minutes=45)):continue
            if key(r) in existing:continue
            g=raw.get((sport,str(r["event_id"])))
            if not g or not matches(g.get("scoreboard_context"),g,now):continue
            c=g["scoreboard_context"]
            if utc(c["start_utc"])!=start or utc(c["observed_utc"])>now:continue
            if (str(g["home_id"]),str(g["away_id"]))!=(str(r["home_id"]),str(r["away_id"])):continue
            p=r.get("raw_home_probability")
            if p is None or not np.isfinite(p) or not 0<=p<=1 or not r.get("model_sha256"): continue
            targets.append((r,dict(g,date=start,neutral_site=c.get("neutral_site"),schedule_observed_utc=c["observed_utc"])))
        model=package["sports"].get(sport) if valid else None
        # Include all verified upcoming schedule observations, even events without a champion pair.
        schedule=[]
        for g in upcoming:
            if g["sport"]==sport and matches(g.get("scoreboard_context"),g,now):
                c=g["scoreboard_context"]; schedule.append(dict(g,date=utc(g["date"]),neutral_site=c.get("neutral_site"),schedule_observed_utc=c["observed_utc"]))
        target_features={}
        if model and targets:
            result=examples([r for r in hist if r["sport"]==sport],now,evidence,boxes,schedule)
            target_features={r["event_id"]:r for r in result if r["actual"] is None}
        for r,g in targets:
            item=dict(sport=sport,event_id=str(r["event_id"]),home_id=str(r["home_id"]),away_id=str(r["away_id"]),
                start_utc=utc(r["start_utc"]).isoformat(),captured_utc=now.isoformat(),champion_prediction_utc=r["prediction_utc"],
                champion_observed_utc=r["observed_utc"],schedule_observed_utc=g["schedule_observed_utc"],champion=float(r["raw_home_probability"]),
                champion_sha=r["model_sha256"],version=VERSION,grade="PENDING",actual=None,status="CHALLENGER_UNAVAILABLE")
            target=target_features.get(item["event_id"])
            if model and target:
                vals=predict_components(model,target)
                if vals:
                    keys=sorted(vals); tag="+".join(keys)
                    prior=[p for p in ledger if p["sport"]==sport and p.get("model_set")==tag and p.get("grade")=="GRADED" and utc(p["graded_utc"])<=now and utc(p["start_utc"])<=now-pd.Timedelta(hours=24)]
                    w=weights(prior,keys)
                    equal=float(np.mean(list(vals.values()))); adaptive=float(sum(w[k]*vals[k] for k in keys))
                    item.update(status="PAIRED_SHADOW",model_set=tag,package_sha=package_sha,trained_utc=package["trained_utc"],
                        components=vals,weights=w,equal=equal,adaptive=adaptive,advanced_evidence=target["advanced_known"])
                    calibrated=probability_fit(prior,[item],("adaptive",))
                    if calibrated is not None:item["calibrated"]=float(calibrated[0])
            # Append once even if challenger unavailable, so coverage denominator is honest.
            ledger.append(item); existing.add(key(item))
    return ledger,score(ledger)


def run(upcoming,history,outcomes,now,root,package_path,archive="audit_archive",production_selected=0):
    root=Path(root); ledger_path=root/"v4_ledger.json"
    ledger=json.loads(ledger_path.read_text()) if ledger_path.exists() else []
    if not isinstance(ledger,list):raise ValueError("Invalid v4 ledger")
    package_path=Path(package_path); package=None; digest=None
    if package_path.is_file():
        digest=hashlib.sha256(package_path.read_bytes()).hexdigest()
        package=joblib.load(package_path)
    if (root/"history.csv").is_file():
        history,_=merged_history(root/"history.csv",archive)
    ledger,report=capture(upcoming,history,outcomes,now,package,ledger,load_context(root/"audit_context"),load_boxes(archive),digest)
    atomic_json(ledger_path,ledger)
    result=dict(version=VERSION,generated_utc=utc(now).isoformat(),mode="TRACK_ONLY",production="V4_SELECTED" if production_selected else "UNCHANGED",production_selected=production_selected,ledger_rows=len(ledger),sports=report)
    atomic_json(root/"v4_scorecard.json",result)
    return result


def select_production(upcoming,history,incumbents,now,package,ledger,approval,evidence=(),boxes=None,package_sha=None):
    """Opt-in reviewed v4 selection; independently re-check the actual paired gate.

    Default is incumbent. Use precisely the prospective candidate and component
    set that passed review; do not grant approval from a scorecard alone.
    Existing publication/lock code remains the sole authority for pick locks.
    """
    now=utc(now)
    if not isinstance(approval,dict) or approval.get("version")!=VERSION or not package_sha:
        return incumbents
    reviewed=set()
    for a in approval.get("approved",[]):
        stamp=utc(a.get("reviewed_utc"))
        if not pd.isna(stamp) and stamp<=now:
            reviewed.add((a.get("sport"),a.get("champion_sha"),a.get("model_set")))
    if not reviewed:
        return incumbents
    eligible_history=[r for r in ledger if utc(r.get('start_utc'))<=now-pd.Timedelta(hours=24)
                      and (r.get('grade')!='GRADED' or utc(r.get('graded_utc'))<=now)]
    gates=score(eligible_history)
    passed={(sport,c["champion_sha"],c["model_set"]) for sport,report in gates.items()
            for c in report["cohorts"] if c["eligible_for_review"]}
    allowed=reviewed & passed
    if not allowed:
        return incumbents
    # Generate a fresh candidate from the identical capture pipeline without
    # rewriting the private prospective ledger or its original forecasts.
    targets=[dict(r,observed_utc=now.isoformat()) for r in incumbents
             if any(a[:2]==(r.get("sport"),r.get("model_sha256")) for a in allowed)]
    if not targets:
        return incumbents
    keys={key(r) for r in targets}
    prior=[dict(r) for r in ledger if key(r) not in keys]
    fresh,_=capture(upcoming,history,{"predictions":targets},now,package,prior,evidence,boxes,package_sha)
    candidates={key(r):r for r in fresh if key(r) in keys and r.get("status")=="PAIRED_SHADOW"
                and r.get("captured_utc")==now.isoformat()
                and (r["sport"],r["champion_sha"],r["model_set"]) in allowed}
    output=[]
    for r in incumbents:
        c=candidates.get(key(r))
        if c is None or r.get("locked"):
            output.append(r)
            continue
        p=c["adaptive"]
        if not np.isfinite(p) or not 0<=p<=1 or p==.5:
            output.append(r)
            continue
        output.append(dict(r,model_version=VERSION,model_sha256=package_sha,model="V4_ADAPTIVE",
                           prediction_utc=now.isoformat(),raw_home_probability=p,raw_away_probability=1-p,
                           predicted_winner=r["home"] if p>.5 else r["away"],reason=None,
                           calibrated=False,incumbent_model_sha256=r["model_sha256"]))
    return output


def production_transform(upcoming,history,incumbents,now,root,package_path,approval_path,archive="audit_archive"):
    """Read trusted local artifacts only; missing or malformed state is fallback."""
    try:
        approval=json.loads(Path(approval_path).read_text())
        root=Path(root); package_path=Path(package_path)
        ledger=json.loads((root/"v4_ledger.json").read_text())
        digest=hashlib.sha256(package_path.read_bytes()).hexdigest()
        package=joblib.load(package_path)
        if (root/"history.csv").is_file():
            history,_=merged_history(root/"history.csv",archive)
        return select_production(upcoming,history,incumbents,now,package,ledger,approval,
                                 load_context(root/"audit_context"),load_boxes(archive),digest)
    except Exception as exc:
        print("V4_PRODUCTION_FALLBACK",type(exc).__name__)
        return incumbents


def main():
    p=argparse.ArgumentParser();p.add_argument("--torch",action="store_true");p.add_argument("--output",default="v4_models/bundle.joblib");p.add_argument("--history",default="backend_state/history.csv");p.add_argument("--archive",default="audit_archive");p.add_argument("--context",default="backend_state/audit_context");p.add_argument("--offline-test",action="store_true")
    a=p.parse_args()
    if not a.offline_test and not 0<=datetime.now(ZoneInfo("America/New_York")).hour<4:
        raise SystemExit("Training is restricted to 00:00–04:00 Eastern")
    history,conflicts=merged_history(a.history,a.archive)
    result=train(history,pd.Timestamp.now(tz="UTC"),load_context(a.context),load_boxes(a.archive),a.torch)
    dest=Path(a.output); dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_suffix(".tmp");joblib.dump(result,tmp,compress=3);tmp.replace(dest)
    print("V4_TRAIN",json.dumps(dict(version=VERSION,archive_conflicts=conflicts,trained_utc=result["trained_utc"],
        sports={s:{"training_games":v["training_games"],"models":list(v["models"]),"margin":v["margin"] is not None,"torch":v["torch"] is not None} for s,v in result["sports"].items()}),allow_nan=False))


if __name__=="__main__":main()
