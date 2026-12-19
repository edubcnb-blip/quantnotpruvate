"""Offline, chronological model comparisons. No network or market API calls."""
from pathlib import Path
import argparse
import json

import numpy as np
import pandas as pd

from outcome_engine import history_frame, utc
from intelligence_engine import chronological_elo
from results_ledger import compare_totals, summarize_totals, summarize_winners
from shadow_research import (SPORTS, BASE_MODELS, ALGORITHMS, VERSION, EMBARGO,
                             training_examples, fit_models, ensemble_weights)


def brier(rows, model):
    return float(np.mean([(r[model]-r["actual"])**2 for r in rows])) if rows else None


def assess(history, now, days=28, recorded_totals=(), recorded_winners=(), include_torch=False):
    if include_torch:
        from torch_challenger import fit as torch_fit, predict as torch_predict, MODEL as TORCH_MODEL, calibrate, gated_weight, fit_regularized
    now = utc(now)
    end = now - EMBARGO
    beginning = end.floor("D") - pd.Timedelta(days=days)
    h = history_frame(history)
    report = {"version": VERSION, "generated_utc": now.isoformat(),
              "scope": "OFFLINE_WALK_FORWARD", "window_start_utc": beginning.isoformat(),
              "last_observation_cutoff_utc": end.isoformat(), "provider_requests": 0,
              "sports": {}, "totals_recorded": {}}
    elo_probabilities=chronological_elo(history,now)
    report["recorded_winners"]=summarize_winners(recorded_winners,history,now.to_pydatetime(),beginning.to_pydatetime())
    graded_totals=compare_totals([],history,now.to_pydatetime(),recorded_totals)
    graded_totals=[r for r in graded_totals if beginning <= utc(r["start_utc"]) <= now]
    for sport in SPORTS:
        sport_totals=[r for r in graded_totals if r["sport"]==sport]
        report["totals_recorded"][sport]=summarize_totals(sport_totals)
        rows = h[h.sport == sport].to_dict("records")
        _, x, y, dates, ids = training_examples(rows, now, include_ids=True)
        ids=np.asarray(ids)
        dates = np.array(dates, dtype=object)
        x = np.asarray(x)
        y = np.asarray(y)
        scored, folds = [], []
        for start in pd.date_range(beginning, end, freq="7D"):
            if not len(dates):
                break
            stop = min(start + pd.Timedelta(days=7), end + pd.Timedelta(microseconds=1))
            train = dates <= start - EMBARGO
            test = (dates >= start) & (dates < stop)
            if not test.any():
                continue
            models = fit_models(x[train], y[train])
            if not models:
                continue
            # Exclude the preceding 24h of outcomes from weight updates.
            prior = [r for r in scored if r["date"] <= start-EMBARGO]
            weights = ensemble_weights({k:brier(prior,k) for k in BASE_MODELS} if prior else {},len(prior))
            preds = {k:m.predict_proba(x[test])[:,list(m.classes_).index(1)] for k,m in models.items()}
            preds["ENSEMBLE"] = np.mean([preds[k] for k in BASE_MODELS],axis=0)
            preds["ADAPTIVE"] = sum(weights[k]*preds[k] for k in BASE_MODELS)
            torch_weight = None
            regularized_metadata = None
            if include_torch:
                challenger = torch_fit(x[train], y[train])
                if challenger is not None:
                    preds[TORCH_MODEL] = torch_predict(challenger, x[test])
                    preds["ADAPTIVE_TORCH_20"] = .8 * preds["ADAPTIVE"] + .2 * preds[TORCH_MODEL]
                    calibrated = calibrate(prior, preds[TORCH_MODEL])
                    if calibrated is not None:
                        preds["TORCH_CALIBRATED"] = calibrated
                        preds["ADAPTIVE_CAL_TORCH_20"] = .8 * preds["ADAPTIVE"] + .2 * calibrated
                        torch_weight = gated_weight(prior)
                        preds["ADAPTIVE_CAL_TORCH_GATED"] = (1-torch_weight)*preds["ADAPTIVE"] + torch_weight*calibrated
                    regularized = fit_regularized(x[train], y[train], dates[train])
                    if regularized is not None:
                        model, regularized_metadata = regularized
                        preds["TORCH_REGULARIZED"] = torch_predict(model, x[test])
                        preds["ADAPTIVE_TORCH_REG_20"] = .8*preds["ADAPTIVE"] + .2*preds["TORCH_REGULARIZED"]


            for i,(d,actual,eid) in enumerate(zip(dates[test],y[test],ids[test])):
                scored.append({"date":d,"actual":int(actual),"ELO_SHRUNK":elo_probabilities.get((sport,eid)),**{k:float(v[i]) for k,v in preds.items()}})
            folds.append({"start_utc":start.isoformat(),"training_games":int(train.sum()),
                          "test_games":int(test.sum()),"weights":weights,
                          **({"research_torch_weight":torch_weight,"torch_regularized":regularized_metadata} if include_torch else {})})
        base_scores = {k:brier(scored,k) for k in BASE_MODELS} if scored else {}
        metrics = {}
        for k in ALGORITHMS:
            wins=sum((r[k]>.5)==bool(r["actual"]) for r in scored if r[k]!=.5)
            losses=sum((r[k]>.5)!=bool(r["actual"]) for r in scored if r[k]!=.5)
            metrics[k]={"brier":brier(scored,k),"wins":wins,"losses":losses,
                        "no_call":len(scored)-wins-losses,"accuracy":wins/(wins+losses) if wins+losses else None}
        matched=[r for r in scored if r["ELO_SHRUNK"] is not None]
        # Exact same held-out events for fair comparisons; never promote or weight Elo from this report.
        comparison={"samples":len(matched),"source":"RETROSPECTIVE_OUT_OF_SAMPLE",
                    "brier":{k:brier(matched,k) for k in (*ALGORITHMS,"ELO_SHRUNK")},
                    "accuracy":{k:float(np.mean([(r[k]>.5)==bool(r["actual"]) for r in matched if r[k]!=.5]))
                                if any(r[k]!=.5 for r in matched) else None for k in (*ALGORITHMS,"ELO_SHRUNK")},
                    "neutral_brier":.25 if matched else None}
        report["sports"][sport] = {"samples":len(scored),"folds":folds,"base_brier":base_scores,
                                   "matched_challenger":comparison,
                                   "metrics":metrics,"next_weights":ensemble_weights(base_scores,len(scored))}
        if include_torch:
            matched_torch = [r for r in scored if TORCH_MODEL in r]
            compared = (*ALGORITHMS, TORCH_MODEL, "ADAPTIVE_TORCH_20")
            report["sports"][sport]["torch_challenger"] = {
                "mode": "TRACK_ONLY", "calibrated": False,
                "status": "SCORED" if matched_torch else "INSUFFICIENT_HISTORY",
                "samples": len(matched_torch),
                "candidate_torch_weight": .2,
                "brier_delta_vs_adaptive": (brier(matched_torch, "ADAPTIVE_TORCH_20") - brier(matched_torch, "ADAPTIVE")) if matched_torch else None,
                "log_loss": {k: float(np.mean([-r["actual"] * np.log(np.clip(r[k], 1e-7, 1-1e-7)) - (1-r["actual"]) * np.log(np.clip(1-r[k], 1e-7, 1-1e-7)) for r in matched_torch])) if matched_torch else None for k in compared},
                "brier": {k: brier(matched_torch, k) for k in compared},
                "accuracy": {k: float(np.mean([(r[k] > .5) == bool(r["actual"])
                    for r in matched_torch if r[k] != .5]))
                    if any(r[k] != .5 for r in matched_torch) else None for k in compared},
            }
            calibrated_rows = [r for r in matched_torch if "TORCH_CALIBRATED" in r]
            cal_keys = ("ADAPTIVE", TORCH_MODEL, "ADAPTIVE_TORCH_20", "TORCH_CALIBRATED",
                        "ADAPTIVE_CAL_TORCH_20", "ADAPTIVE_CAL_TORCH_GATED")
            report["sports"][sport]["torch_calibration"] = {
                "mode": "TRACK_ONLY", "samples": len(calibrated_rows),
                "status": "SCORED" if calibrated_rows else "INSUFFICIENT_PRIOR_FOLDS",
                "brier": {k: brier(calibrated_rows, k) for k in cal_keys},
                "accuracy": {k: float(np.mean([(r[k] > .5) == bool(r["actual"])
                    for r in calibrated_rows if r[k] != .5]))
                    if any(r[k] != .5 for r in calibrated_rows) else None for k in cal_keys},
                "log_loss": {k: float(np.mean([-r["actual"] * np.log(np.clip(r[k], 1e-7, 1-1e-7))
                    - (1-r["actual"]) * np.log(np.clip(1-r[k], 1e-7, 1-1e-7))
                    for r in calibrated_rows])) if calibrated_rows else None for k in cal_keys},
            }
            reg_rows = [r for r in matched_torch if "TORCH_REGULARIZED" in r]
            reg_keys = ("ADAPTIVE", TORCH_MODEL, "ADAPTIVE_TORCH_20",
                        "TORCH_REGULARIZED", "ADAPTIVE_TORCH_REG_20")
            report["sports"][sport]["torch_regularized"] = {
                "mode": "TRACK_ONLY", "samples": len(reg_rows),
                "status": "SCORED" if reg_rows else "INSUFFICIENT_HISTORY",
                "brier": {k: brier(reg_rows, k) for k in reg_keys},
                "accuracy": {k: float(np.mean([(r[k] > .5) == bool(r["actual"])
                    for r in reg_rows if r[k] != .5]))
                    if any(r[k] != .5 for r in reg_rows) else None for k in reg_keys},
                "log_loss": {k: float(np.mean([-r["actual"] * np.log(np.clip(r[k], 1e-7, 1-1e-7))
                    - (1-r["actual"]) * np.log(np.clip(1-r[k], 1e-7, 1-1e-7))
                    for r in reg_rows])) if reg_rows else None for k in reg_keys},
            }
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--history",default="backend_state/history.csv")
    parser.add_argument("--output",default="overnight_state/backtest.json")
    parser.add_argument("--torch", action="store_true", help="Evaluate optional Torch model on identical held-out games")
    args=parser.parse_args()
    history=pd.read_csv(args.history,dtype={"home_id":str,"away_id":str,"event_id":str})
    if history.empty:
        raise SystemExit("Missing historical outcomes; no backtest performed.")
    recorded=Path("backend_state/total_results.json")
    totals=json.loads(recorded.read_text()) if recorded.exists() else []
    shadow=Path("backend_state/shadow_research/ledger.json")
    winners=json.loads(shadow.read_text()) if shadow.exists() else []
    result=assess(history.to_dict("records"),pd.Timestamp.now(tz="UTC"),recorded_totals=totals,recorded_winners=winners,include_torch=args.torch)
    result["recorded_totals_available"]=recorded.exists()
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,indent=2,allow_nan=False))
    tmp.replace(path)
    print("OVERNIGHT_BACKTEST",json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()

