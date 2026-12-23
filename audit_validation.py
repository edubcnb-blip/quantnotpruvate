"""Consolidated chronological validation after all candidate implementations.

Research only; no model promotion. The final dated holdout is fixed by the
caller. Development-only selection, matched comparisons, no historical picks.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from audit_history import merged_history, SPORT_PATHS
from audit_advanced import examples, lr, gb, probability_fit, SPORT_METRICS, BOX_METRICS, tuned_tree, hist_tree, recency_lr, margin_probability, isotonic_fit
from audit_metrics import metrics, paired_interval, calibration
from outcome_engine import history_frame, utc
from shadow_research import fit_models, BASE_MODELS, EMBARGO
from audit_features import training_examples as matched_examples

VERSION="audit_batch_v2"
GROUPS={"LAST4":[0,1],"DAYS14":[2,3],"OVERALL":[4,5],"VENUE":[6,7],"COUNTS":[8,9,11],"REST":[10]}
STACK_KEYS=(*BASE_MODELS,"ELO_IMPROVED","LR_ADVANCED","GB_ADVANCED")
CALIBRATABLE=("LR","RF","GB","EQUAL","ELO_IMPROVED","LR_ADVANCED","GB_ADVANCED","TORCH_REFIT")
CANDIDATES=("ELO_IMPROVED","LR_ELO_REST","LR_ADVANCED","GB_ADVANCED","ADVANCED_EQUAL","LR_PRUNED",
            "STACKED","TORCH_REFIT",*("CALIBRATED_"+k for k in CALIBRATABLE),"RF_TUNED","GB_TUNED","HIST_GB","ELO_UNCERTAINTY","LR_RECENCY","LR_DIFF","MARGIN_PROB","ISOTONIC_EQUAL")


def scorecard(rows, keys):
    # Every individual comparison uses exactly the same eligible events.
    out={}
    for k in keys:
        matched=[r for r in rows if k in r and "EQUAL" in r]
        out[k]={"baseline":metrics(matched,"EQUAL"),"candidate":metrics(matched,k),
                "paired_log_loss":paired_interval(matched,"EQUAL",k),
                "calibration":calibration(matched,k),"coverage":len(matched)/len(rows) if rows else 0.}
    return out


def choose(dev, min_games=100):
    # Choose on a common cohort, not selectively favorable candidate coverage.
    keys=[k for k in CANDIDATES if sum(k in r for r in dev)>=max(min_games,.9*len(dev))]
    cohort=[r for r in dev if all(k in r for k in keys)]
    if not keys or len(cohort)<max(min_games,.8*len(dev)): return "EQUAL"
    baseline=metrics(cohort,"EQUAL")
    eligible=[(metrics(cohort,k)["log_loss"],k) for k in keys
              if metrics(cohort,k)["brier"]<=baseline["brier"] and metrics(cohort,k)["log_loss"]<baseline["log_loss"]]
    return min(eligible)[1] if eligible else "EQUAL"


def assess(history, now, holdout_start, days=365, evidence=(), include_torch=False, boxes=None):
    now,holdout_start=utc(now),utc(holdout_start)
    if pd.isna(holdout_start) or holdout_start>=now-EMBARGO or days<1:
        raise ValueError("Require fixed historical holdout before the embargo cutoff")
    beginning=holdout_start-pd.Timedelta(days=days)
    normalized=history_frame(history).to_dict("records")
    raw={(str(r["sport"]),str(r["event_id"])):r for r in history}
    rows=[dict(r,season=raw[(str(r["sport"]),str(r["event_id"]))].get("season"),
                       neutral_site=raw[(str(r["sport"]),str(r["event_id"]))].get("neutral_site")) for r in normalized]
    report=dict(version=VERSION,mode="TRACK_ONLY",generated_utc=now.isoformat(),
                holdout_start=holdout_start.isoformat(),scope="RETROSPECTIVE_FINAL_START_PROXY",
                forecast_lead_hours=1,holdout_model_fit="FROZEN_AT_START",
                promotion="BLOCKED_TIMESTAMPED_PROSPECTIVE_HOLDOUT_REQUIRED",sports={})
    for sport in SPORT_PATHS:
        past=[r for r in rows if r["sport"]==sport and r["date"]<=now-EMBARGO]
        lx,_,_,ids=matched_examples(past,now,use_schedule=False)
        legacy={eid:f for eid,f in zip(ids,lx)}
        sx,_,_,sids=matched_examples(past,now,use_schedule=True)
        scheduled={eid:f for eid,f in zip(sids,sx)}
        advanced=[r for r in examples(past,now,evidence,boxes) if r["event_id"] in legacy]
        coverage=dict(finals=len(past),matched_features=len(advanced),
                      start=past[0]["date"].isoformat() if past else None,
                      end=past[-1]["date"].isoformat() if past else None,
                      venue_known=sum(r["venue_known"] for r in advanced),
                      advanced_evidence_values=int(sum(r["advanced_known"] for r in advanced)),
                      advanced_fields=[*SPORT_METRICS[sport],"reported_out_count","reported_questionable_count"],boxscore_fields=list(BOX_METRICS[sport]))
        if not advanced:
            report["sports"][sport]=dict(coverage=coverage,status="INSUFFICIENT_HISTORY"); continue
        x=np.asarray([r["x"] for r in advanced]); old=np.asarray([legacy[r["event_id"]] for r in advanced])
        schedule_x=np.asarray([scheduled[r["event_id"]] for r in advanced])
        margin=np.asarray([r["margin"] for r in advanced])
        y=np.asarray([r["actual"] for r in advanced]); dates=pd.DatetimeIndex([r["date"] for r in advanced])
        scored=[]; folds=[]
        # Monthly fitting controls compute; cutoff applies to model fit and feature realization.
        edges=sorted(set(pd.date_range(beginning,now-EMBARGO,freq="28D").tolist()+[holdout_start,now-EMBARGO+pd.Timedelta(microseconds=1)]))
        for start,stop in zip(edges,edges[1:]):
            train=dates<=min(start,holdout_start)-pd.Timedelta(hours=25); test=(dates>=start)&(dates<stop)
            if not test.any(): continue
            baseline=fit_models(old[train],y[train])
            if not baseline: continue
            pred={k:m.predict_proba(old[test])[:,list(m.classes_).index(1)] for k,m in baseline.items()}
            pred["EQUAL"]=np.mean([pred[k] for k in BASE_MODELS],axis=0)
            pred["COIN"]=np.full(int(test.sum()),.5)
            pred["HOME_RATE"]=np.full(int(test.sum()),np.mean(y[train]))
            pred["ELO_PLAIN"]=np.asarray([r["plain_elo"] for r,t in zip(advanced,test) if t])
            pred["ELO_IMPROVED"]=np.asarray([r["elo"] for r,t in zip(advanced,test) if t])
            pred["ELO_UNCERTAINTY"]=np.asarray([r["uncertainty_elo"] for r,t in zip(advanced,test) if t])
            # Legacy-shape corrected rest plus advanced features tested separately.
            model=lr(old[train],y[train])
            pred["LR_MATCHED"]=model.predict_proba(old[test])[:,1]
            model=lr(schedule_x[train],y[train])
            pred["LR_SCHEDULE"]=model.predict_proba(schedule_x[test])[:,1]
            model=lr(x[train],y[train]); pred["LR_ADVANCED"]=model.predict_proba(x[test])[:,1]
            # Difference-first and recent-form candidates, with no outer-label tuning.
            diff_cols=list(range(24,40))
            diff_model=lr(x[train][:,diff_cols],y[train])
            pred["LR_DIFF"]=diff_model.predict_proba(x[test][:,diff_cols])[:,1]
            recent=recency_lr(x[train],y[train],dates[train])
            if recent is not None: pred["LR_RECENCY"]=recent[0].predict_proba(x[test])[:,1]
            mp=margin_probability(x[train],margin[train],dates[train],x[test])
            if mp is not None: pred["MARGIN_PROB"]=mp
            tree=gb(x[train],y[train]); pred["GB_ADVANCED"]=tree.predict_proba(x[test])[:,1]
            # Optional bounded tuning on inner time folds; never consult outer labels.
            for kind in ("RF","GB"):
                tuned=tuned_tree(x[train],y[train],dates[train],kind)
                if tuned is not None: pred[kind+"_TUNED"]=tuned[0].predict_proba(x[test])[:,1]
            hist=hist_tree(x[train],y[train])
            if hist is not None: pred["HIST_GB"]=hist.predict_proba(x[test])[:,1]
            pred["ADVANCED_EQUAL"]=np.mean([pred["LR_ADVANCED"],pred["GB_ADVANCED"],pred["ELO_IMPROVED"]],axis=0)
            cols=[10,22,34,36,37,38,39]
            m=lr(x[train][:,cols],y[train]); pred["LR_ELO_REST"]=m.predict_proba(x[test][:,cols])[:,1]
            # Remove redundant home-away difference block and overall win/margin pairs.
            keep=[i for i in range(x.shape[1]) if i not in set(range(24,36))|{4,5,16,17}]
            model=lr(x[train][:,keep],y[train]); pred["LR_PRUNED"]=model.predict_proba(x[test][:,keep])[:,1]
            # Same algorithm, same folds, one dropped feature group at a time.
            for group,cols in GROUPS.items():
                drop={block*12+i for block in range(3) for i in cols}
                keep=[i for i in range(x.shape[1]) if i not in drop]
                m=lr(x[train][:,keep],y[train]); pred["ABLATE_"+group]=m.predict_proba(x[test][:,keep])[:,1]
            if include_torch:
                from audit_torch import refit_predict
                result=refit_predict(x[train],y[train],dates[train],x[test])
                if result is not None: pred["TORCH_REFIT"],_=result
            fold_rows=[dict(date=d,actual=int(a),event_id=e,**{k:float(v[i]) for k,v in pred.items()})
                       for i,(d,a,e) in enumerate(zip(dates[test],y[test],[r["event_id"] for r,t in zip(advanced,test) if t]))]
            # Freeze second-level fit to development predictions once holdout starts.
            prior=[r for r in scored if r["date"]<=min(start,holdout_start)-pd.Timedelta(hours=25)]
            specifications=[("CALIBRATED_"+k,(k,)) for k in CALIBRATABLE if k in pred]
            specifications.append(("STACKED",STACK_KEYS))
            for key,keys in specifications:
                p=probability_fit(prior,fold_rows,keys)
                if p is not None:
                    for r,v in zip(fold_rows,p): r[key]=float(v)
            iso=isotonic_fit(prior,fold_rows,"EQUAL")
            if iso is not None:
                for r,v in zip(fold_rows,iso): r["ISOTONIC_EQUAL"]=float(v)
            scored.extend(fold_rows); folds.append(dict(start=start.isoformat(),train=int(train.sum()),test=int(test.sum())))
        dev=[r for r in scored if r["date"]<holdout_start]
        hold=[r for r in scored if r["date"]>=holdout_start]
        chosen=choose(dev)
        matched=[r for r in hold if chosen in r]
        gate=paired_interval(matched,"EQUAL",chosen); base=metrics(matched,"EQUAL"); challenger=metrics(matched,chosen)
        passes=bool(chosen!="EQUAL" and len(matched)>=100 and len(matched)>=.9*len(hold) and gate["ci95"] and gate["ci95"][1]<0 and challenger["brier"]<=base["brier"])
        keys=("COIN","HOME_RATE","ELO_PLAIN",*BASE_MODELS,"EQUAL","LR_MATCHED","LR_SCHEDULE",*CANDIDATES)
        rest_pair=[r for r in dev if "LR_MATCHED" in r and "LR_SCHEDULE" in r]
        ablations={"SCHEDULE_ONLY":{"baseline":metrics(rest_pair,"LR_MATCHED"),
            "candidate":metrics(rest_pair,"LR_SCHEDULE"),
            "paired":paired_interval(rest_pair,"LR_MATCHED","LR_SCHEDULE")}}
        for k in GROUPS:
            kk="ABLATE_"+k; m=[r for r in dev if kk in r]
            ablations[k]={"full":metrics(m,"LR_ADVANCED"),"dropped":metrics(m,kk),
                          "paired":paired_interval(m,"LR_ADVANCED",kk)}
        report["sports"][sport]=dict(coverage=coverage,status="SCORED" if scored else "INSUFFICIENT_HISTORY",
            development_samples=len(dev),holdout_samples=len(hold),folds=folds,development=scorecard(dev,keys),
            selected_on_development=chosen,holdout=dict(baseline=base,candidate=challenger,paired=gate,
            research_gate_pass=passes,matched_coverage=len(matched)/len(hold) if hold else 0.,
            baseline_calibration=calibration(matched,"EQUAL"),candidate_calibration=calibration(matched,chosen)),ablation_development=ablations)
    return report


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--history",default="backend_state/history.csv")
    p.add_argument("--archive",default="audit_archive")
    p.add_argument("--evidence",default="audit_archive/evidence.json")
    p.add_argument("--context",default="backend_state/audit_context")
    p.add_argument("--holdout-start",required=True)
    p.add_argument("--days",type=int,default=365)
    p.add_argument("--torch",action="store_true")
    p.add_argument("--output",default="overnight_state/audit_batch_v1.json")
    a=p.parse_args()
    if a.output in ("overnight_state/backtest.json","overnight_state/torch-backtest.json"):
        p.error("Candidate output must be separate from active weights")
    history,conflicts=merged_history(a.history,a.archive)
    ev=json.loads(Path(a.evidence).read_text()) if Path(a.evidence).exists() else []
    from audit_context import load as load_context
    ev.extend(load_context(a.context))
    from audit_boxscores import load
    result=assess(history,pd.Timestamp.now(tz="UTC"),a.holdout_start,a.days,ev,a.torch,load(a.archive))
    result["archive_conflicts"]=conflicts
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp"); tmp.write_text(json.dumps(result,allow_nan=False)); tmp.replace(path)
    print("AUDIT_VALIDATION",json.dumps(result,allow_nan=False))


if __name__=="__main__": main()

