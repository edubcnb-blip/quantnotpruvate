"""Shadow outcome learner: fresh statistical research, not a betting engine.

Reads already collected ESPN final scores. Uses a conservative 24h event-start
embargo because authoritative completion timestamps are unavailable. Does not
call a data provider, publish forecasts, or change dashboard/money mode.
"""
from collections import defaultdict
from pathlib import Path
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from outcome_engine import history_frame, utc

VERSION = "shadow_outcome_v2"
SPORTS = ("NBA", "NFL", "NHL", "NCAAB", "NCAAF")
BASE_MODELS = ("LR", "RF", "GB")
ALGORITHMS = (*BASE_MODELS, "ENSEMBLE", "ADAPTIVE")
EMBARGO = pd.Timedelta(hours=24)


def team_features(rows, at, venue):
    if len(rows) < 3:
        return None
    def summarize(sample):
        wins = np.mean([r[1] > r[2] for r in sample])
        margin = np.mean([r[1] - r[2] for r in sample])
        return [float(wins), float(margin)]
    recent = [r for r in rows if r[0] >= at - pd.Timedelta(days=14)]
    split = [r for r in rows if r[3] == venue]
    # An absent split/window falls back to the overall documented sample.
    rest = min(336., (at - rows[-1][0]).total_seconds() / 3600)
    return (summarize(rows[-4:]) + summarize(recent or rows) + summarize(rows)
            + summarize(split or rows) + [len(recent), len(split), rest, len(rows)])


def features(teams, g, at):
    home = team_features(teams[str(g["home_id"])], at, "home")
    away = team_features(teams[str(g["away_id"])], at, "away")
    if home is None or away is None:
        return None
    return home + away + [h - a for h, a in zip(home, away)]


def add_result(teams, row):
    t, h, a = row["date"], float(row["home_score"]), float(row["away_score"])
    teams[str(row["home_id"])].append((t, h, a, "home"))
    teams[str(row["away_id"])].append((t, a, h, "away"))


def training_examples(rows, now, include_ids=False):
    """Build chronological features; update each team's history only after embargo."""
    teams, x, y, dates = defaultdict(list), [], [], []
    cursor = 0
    ids = []
    eligible = [r for r in rows if r["date"] <= now - EMBARGO]
    for g in eligible:
        at = g["date"]
        while cursor < len(eligible) and eligible[cursor]["date"] <= at - EMBARGO:
            add_result(teams, eligible[cursor])
            cursor += 1
        f = features(teams, g, at)
        if f is not None and g["home_score"] != g["away_score"]:
            x.append(f)
            y.append(int(g["home_score"] > g["away_score"]))
            dates.append(at)
            ids.append(str(g["event_id"]))
    for g in eligible[cursor:]:
        add_result(teams, g)
    return (teams,x,y,dates,ids) if include_ids else (teams,x,y,dates)


def training_data(rows, now):
    teams, x, y, _ = training_examples(rows, now)
    return teams, x, y


def fit_models(x, y):
    if len(y) < 40 or len(set(y)) < 2:
        return {}
    models = {
        "LR": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)),
        "RF": RandomForestClassifier(n_estimators=120, min_samples_leaf=8, max_depth=8,
                                     random_state=42, n_jobs=1),
        "GB": GradientBoostingClassifier(n_estimators=60, max_depth=2, min_samples_leaf=8,
                                         learning_rate=.05, random_state=42),
    }
    for model in models.values():
        model.fit(x, y)
    return models


def ensemble_weights(scores, samples):
    """Bounded inverse-Brier weights, shrunk toward equal weighting.

    Scores must derive from previously observed walk-forward predictions.
    Small samples deliberately cannot dominate the ensemble.
    """
    equal = {k: 1/len(BASE_MODELS) for k in BASE_MODELS}
    if samples < 30 or any(k not in scores or not np.isfinite(scores[k]) or
                           not 0 <= scores[k] <= 1 for k in BASE_MODELS):
        return equal
    raw = {k: 1/(.05+scores[k]) for k in BASE_MODELS}
    total = sum(raw.values())
    shrink = samples/(samples+100)
    return {k: (1-shrink)*equal[k] + shrink*raw[k]/total for k in BASE_MODELS}


def load_weights(path, sport, now):
    equal = ensemble_weights({}, 0)
    try:
        data = json.loads(Path(path).read_text())
        stamp = utc(data["generated_utc"])
        if (data["version"] != VERSION or pd.isna(stamp) or stamp > now or
                now-stamp > pd.Timedelta(hours=72)):
            return equal
        entry = data["sports"][sport]
        return ensemble_weights(entry["base_brier"], entry["samples"])
    except (OSError, ValueError, TypeError, KeyError):
        return equal


def run_models(upcoming, history, now, directory, weights_path=Path('overnight_state/backtest.json')):
    now = utc(now)
    h = history_frame(history)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    ledger_path = directory / "ledger.json"
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else []
    if not isinstance(ledger, list):
        raise ValueError("Invalid shadow ledger")
    first = {(r["sport"], r["event_id"], r["model"], r["version"]): r for r in ledger}
    actuals = {(r["sport"], str(r["event_id"])): r for r in h.to_dict("records")}
    rows, report = [], {}
    for sport in SPORTS:
        past = h[h.sport == sport].to_dict("records")
        teams, x, y = training_data(past, now)
        models = fit_models(x, y)
        weights = load_weights(weights_path, sport, now)
        count = 0
        unavailable = 0
        for g in upcoming:
            if g["sport"] != sport:
                continue
            start = utc(g.get("date", g.get("start_utc")))
            if pd.isna(start) or start <= now:
                continue
            # All inputs are anchored to now for future forecasts, not future start.
            f = features(teams, g, now)
            if f is None or not models:
                unavailable += 1
                continue
            ps = {name: float(model.predict_proba([f])[0, list(model.classes_).index(1)])
                  for name, model in models.items()}
            ps["ENSEMBLE"] = float(np.mean(list(ps.values())))
            ps["ADAPTIVE"] = sum(ps[k]*weights[k] for k in BASE_MODELS)
            count += 1
            for name, p in ps.items():
                if not np.isfinite(p) or not 0 <= p <= 1:
                    raise ValueError("Non-finite shadow output")
                row = {"sport": sport, "event_id": str(g["event_id"]), "home": g["home"],
                       "away": g["away"], "start_utc": start.isoformat(), "prediction_utc": now.isoformat(),
                       "model": name, "version": VERSION, "raw_home_probability": p,
                       "mode": "TRACK_ONLY", "calibrated": False, "training_games": len(y),
                       "ensemble_weights": weights if name == "ADAPTIVE" else None,
                       "result": "PENDING", "brier": None}
                rows.append(row)
                first.setdefault((sport, row["event_id"], name, VERSION), dict(row))
        report[sport] = {"training_games": len(y), "models_fitted": len(models),
                         "matchups_forecast": count, "matchups_unavailable": unavailable,
                         "adaptive_weights": weights}
    for row in first.values():
        final = actuals.get((row["sport"], row["event_id"]))
        if final and final["date"] < now and utc(row["start_utc"]) < now:
            h_score, a_score = final["home_score"], final["away_score"]
            if h_score == a_score:
                row.update(result="TIE", brier=None)
            else:
                y = int(h_score > a_score)
                p = row["raw_home_probability"]
                row.update(result="GRADED", brier=(p-y)**2, actual_home_win=y)
    performance = {}
    for name in ALGORITHMS:
        graded = [r["brier"] for r in first.values() if r["model"] == name and r["version"] == VERSION and r["result"] == "GRADED"]
        performance[name] = {"graded": len(graded), "mean_brier": float(np.mean(graded)) if graded else None}
    summary = {"version": VERSION, "generated_utc": now.isoformat(), "mode": "TRACK_ONLY",
               "calibrated": False, "sports": report, "forecast_rows": len(rows),
               "ledger_rows": len(first), "performance": performance}
    for path, payload in [(directory / "latest.json", {"summary": summary, "forecasts": rows}),
                          (ledger_path, list(first.values()))]:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, allow_nan=False))
        tmp.replace(path)
    return summary
