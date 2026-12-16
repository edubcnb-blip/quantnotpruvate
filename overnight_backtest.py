"""Offline, chronological model comparisons. No network or market API calls."""
from pathlib import Path
import argparse
import json

import numpy as np
import pandas as pd

from outcome_engine import history_frame, utc
from shadow_research import (SPORTS, BASE_MODELS, ALGORITHMS, VERSION, EMBARGO,
                             training_examples, fit_models, ensemble_weights)


def brier(rows, model):
    return float(np.mean([(r[model]-r["actual"])**2 for r in rows])) if rows else None


def assess(history, now, days=28):
    now = utc(now)
    end = now - EMBARGO
    beginning = end.floor("D") - pd.Timedelta(days=days)
    h = history_frame(history)
    report = {"version": VERSION, "generated_utc": now.isoformat(),
              "scope": "OFFLINE_WALK_FORWARD", "window_start_utc": beginning.isoformat(),
              "last_observation_cutoff_utc": end.isoformat(), "provider_requests": 0,
              "sports": {}}
    for sport in SPORTS:
        rows = h[h.sport == sport].to_dict("records")
        _, x, y, dates = training_examples(rows, now)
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
            for i,(d,actual) in enumerate(zip(dates[test],y[test])):
                scored.append({"date":d,"actual":int(actual),**{k:float(v[i]) for k,v in preds.items()}})
            folds.append({"start_utc":start.isoformat(),"training_games":int(train.sum()),
                          "test_games":int(test.sum()),"weights":weights})
        base_scores = {k:brier(scored,k) for k in BASE_MODELS} if scored else {}
        metrics = {k:{"brier":brier(scored,k),
                      "accuracy":float(np.mean([(r[k]>.5)==bool(r["actual"]) for r in scored])) if scored else None}
                   for k in ALGORITHMS}
        report["sports"][sport] = {"samples":len(scored),"folds":folds,"base_brier":base_scores,
                                   "metrics":metrics,"next_weights":ensemble_weights(base_scores,len(scored))}
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--history",default="backend_state/history.csv")
    parser.add_argument("--output",default="overnight_state/backtest.json")
    args=parser.parse_args()
    history=pd.read_csv(args.history,dtype={"home_id":str,"away_id":str,"event_id":str})
    if history.empty:
        raise SystemExit("Missing historical outcomes; no backtest performed.")
    result=assess(history.to_dict("records"),pd.Timestamp.now(tz="UTC"))
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,indent=2,allow_nan=False))
    tmp.replace(path)
    print("OVERNIGHT_BACKTEST",json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
