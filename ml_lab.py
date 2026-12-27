"""Independent four-branch ML lab; offline research, never production routing."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.semi_supervised import SelfTrainingClassifier
from sklearn.tree import DecisionTreeClassifier

from audit_metrics import calibration, metrics, paired_interval
from outcome_engine import history_frame, utc
from shadow_research import BASE_MODELS, EMBARGO, SPORTS, fit_models, training_examples

VERSION = "ml_lab_v1"
BASELINE = "EXISTING_RESEARCH_EQUAL"
SUPERVISED = ("L1_LOGISTIC", "DECISION_TREE", "KNN", "NAIVE_BAYES")
ARMS = (BASELINE, *SUPERVISED, "UNSUPERVISED_AUGMENTED")
MIN_TRAIN = 80


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))


def probability(model, x):
    p = model.predict_proba(x)[:, list(model.classes_).index(1)]
    if not np.all(np.isfinite(p) & (p >= 0) & (p <= 1)):
        raise ValueError("Invalid probability")
    return p


def candidate_probabilities(x, y, xt):
    models = {
        "L1_LOGISTIC": make_pipeline(StandardScaler(), LogisticRegression(
            l1_ratio=1.0, solver="liblinear", C=.25, random_state=42)),
        "DECISION_TREE": DecisionTreeClassifier(max_depth=4, min_samples_leaf=10, random_state=42),
        "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=15)),
        "NAIVE_BAYES": make_pipeline(StandardScaler(), GaussianNB()),
    }
    return {name: probability(model.fit(x, y), xt) for name, model in models.items()}


def unsupervised(x, y, xt):
    """All transforms fit on earlier training features, never held-out games."""
    scale = StandardScaler().fit(x)
    z, zt = scale.transform(x), scale.transform(xt)
    pca = PCA(n_components=min(6, z.shape[1]), random_state=42).fit(z)
    kmeans = KMeans(n_clusters=4, n_init=10, random_state=42).fit(z)
    forest = IsolationForest(n_estimators=64, contamination=.05, random_state=42,
                             n_jobs=1).fit(z)
    def augmented(a):
        distances = kmeans.transform(a)
        return np.column_stack((a, pca.transform(a), distances,
                                forest.decision_function(a), np.max(np.abs(a), axis=1)))
    model = logistic().fit(augmented(z), y)
    diagnostics = {
        "anomaly_count": int((forest.predict(zt) == -1).sum()),
        "zscore_over_3_count": int((np.max(np.abs(zt), axis=1) > 3).sum()),
        "cluster_counts": dict(Counter(str(i) for i in kmeans.predict(zt))),
        "pca_components": int(pca.n_components_),
    }
    return probability(model, augmented(zt)), diagnostics


def semi_supervised(x, labels, xt):
    """Accept earlier rows with -1 for unavailable labels; no held-out features in fit."""
    labels = np.asarray(labels, dtype=int)
    if set(labels) - {-1, 0, 1}:
        raise ValueError("Labels must be -1, 0 or 1")
    known = labels != -1
    if not (~known).any() or set(labels[known]) != {0, 1}:
        return {}, 0
    reference = logistic().fit(x[known], labels[known])
    learner = SelfTrainingClassifier(logistic(), threshold=.85, max_iter=10).fit(x, labels)
    return {"SEMI_LABELLED_ONLY": probability(reference, xt),
            "SEMI_SELF_TRAIN": probability(learner, xt)}, int((learner.transduction_[~known] != -1).sum())


def bandit_arm(prior, cutoff, rng):
    """Simulated epsilon-greedy bandit; negative Brier reward, no stakes.
    Only selected-arm rewards observed at least one embargo before selection.
    """
    rewards = {arm: [] for arm in ARMS}
    for row in prior:
        if row["date"] <= cutoff and row["bandit_arm"] in rewards:
            rewards[row["bandit_arm"]].append(-(row["BANDIT_REPLAY"] - row["actual"])**2)
    if rng.random() < .15:
        return str(rng.choice(ARMS))
    # Pseudocount prevents an early small sample from dominating.
    q = {a: (sum(v) + 10 * (-.25)) / (len(v) + 10) for a, v in rewards.items()}
    return max(ARMS, key=lambda a: q[a])


def assess(history, now, days=28):
    now = utc(now)
    if pd.isna(now) or not 1 <= days <= 90:
        raise ValueError("Require valid as-of time and 1–90 days")
    end = now - EMBARGO
    beginning = end.floor("D") - pd.Timedelta(days=days)
    # Reject future rows before deduplication (including repeated event IDs).
    past = [r for r in history if not pd.isna(utc(r.get("date"))) and utc(r["date"]) <= end]
    h = history_frame(past).dropna(subset=["event_id", "home_id", "away_id"])
    h = h[(h.home_id.astype(str) != h.away_id.astype(str)) &
          (h.date <= end)]
    report = {"version": VERSION, "generated_utc": now.isoformat(), "mode": "TRACK_ONLY",
              "scope": "RETROSPECTIVE_WALK_FORWARD", "promotion": "NOT_AUTHORIZED",
              "provider_requests": 0, "window_start_utc": beginning.isoformat(),
              "last_observation_cutoff_utc": end.isoformat(),
              "embargo_hours": 24, "baseline": BASELINE,
              "baseline_is_production_champion": False,
              "semi_supervised_label_source": "SIMULATED_MASK_ONLY",
              "reinforcement_reward": "NEGATIVE_BRIER_REPLAY_NO_STAKES",
              "sports": {}}
    for sport in SPORTS:
        games = h[h.sport == sport].to_dict("records")
        _, x, y, dates, ids = training_examples(games, now, include_ids=True)
        x, y, dates = np.asarray(x), np.asarray(y), np.asarray(dates, dtype=object)
        actual_scores = {str(g["event_id"]): (float(g["home_score"]), float(g["away_score"])) for g in games}
        scores = np.asarray([actual_scores[i] for i in ids])
        rows, folds, regression = [], [], []
        eligible = 0
        rng = np.random.default_rng(42)
        for start in pd.date_range(beginning, end, freq="7D"):
            if not len(dates):
                break
            stop = min(start + pd.Timedelta(days=7), end + pd.Timedelta(microseconds=1))
            train = dates <= start - EMBARGO
            test = (dates >= start) & (dates < stop)
            n_train, n_test = int(train.sum()), int(test.sum())
            eligible += n_test
            if not n_test or n_train < MIN_TRAIN or set(y[train]) != {0, 1}:
                continue
            a, b, target = x[train], x[test], y[train]
            preds = candidate_probabilities(a, target, b)
            existing = fit_models(a, target)
            preds[BASELINE] = np.mean([probability(existing[k], b) for k in BASE_MODELS], axis=0)
            preds["UNSUPERVISED_AUGMENTED"], diagnostics = unsupervised(a, target, b)
            # Historical labels are intentionally masked only inside the training fold.
            # This is a stress test, not evidence of incoming partially labelled data.
            masked = target.copy()
            masked[np.random.default_rng(42).random(n_train) < .4] = -1
            semi, pseudo = semi_supervised(a, masked, b)
            preds.update(semi)
            arm = bandit_arm(rows, start - EMBARGO, rng)
            preds["BANDIT_REPLAY"] = preds[arm]
            score_pred = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(a, scores[train]).predict(b)
            score_pred = np.maximum(score_pred, 0)
            regression.extend(zip(scores[test].tolist(), score_pred.tolist()))
            for i, (d, actual) in enumerate(zip(dates[test], y[test])):
                rows.append({"date": d, "actual": int(actual), "bandit_arm": arm,
                             **{k: float(v[i]) for k, v in preds.items()}})
            folds.append({"start_utc": start.isoformat(), "train_latest_utc": max(dates[train]).isoformat(),
                          "training_games": n_train, "test_games": n_test,
                          "masked_labels": int((masked == -1).sum()), "pseudo_labels_added": pseudo,
                          "bandit_arm": arm, "unsupervised": diagnostics})
        comparisons = {}
        for name in (*SUPERVISED, "UNSUPERVISED_AUGMENTED", "SEMI_LABELLED_ONLY",
                     "SEMI_SELF_TRAIN", "BANDIT_REPLAY"):
            cohort = [r for r in rows if name in r]
            comparisons[name] = {
                "coverage": len(cohort)/eligible if eligible else 0.,
                "candidate": metrics(cohort, name), "baseline": metrics(cohort, BASELINE),
                "paired_log_loss": paired_interval(cohort, BASELINE, name),
                "calibration": calibration(cohort, name),
            }
        semi_rows = [r for r in rows if "SEMI_SELF_TRAIN" in r]
        reg = {"samples": len(regression), "home_mae": None, "away_mae": None, "total_mae": None}
        if regression:
            actual, predicted = np.asarray(regression).transpose(1,0,2)
            reg.update(home_mae=float(np.abs(actual[:,0]-predicted[:,0]).mean()),
                       away_mae=float(np.abs(actual[:,1]-predicted[:,1]).mean()),
                       total_mae=float(np.abs(actual.sum(axis=1)-predicted.sum(axis=1)).mean()))
        report["sports"][sport] = {
            "status": "SCORED" if rows else "INSUFFICIENT_HISTORY",
            "eligible_feature_games": eligible, "scored_games": len(rows),
            "folds": folds, "baseline_metrics": metrics(rows, BASELINE),
            "comparisons": comparisons,
            "semi_self_train_vs_labelled_only": paired_interval(semi_rows, "SEMI_LABELLED_ONLY", "SEMI_SELF_TRAIN"),
            "multioutput_ridge_score_regression": reg,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", default="backend_state/history.csv")
    parser.add_argument("--days", type=int, default=28)
    parser.add_argument("--output", default="ml_lab_state/report.json")
    args = parser.parse_args()
    source = Path(args.history)
    raw = source.read_bytes()
    import io
    history = pd.read_csv(io.BytesIO(raw), dtype={"event_id":str,"home_id":str,"away_id":str})
    if history.empty:
        raise SystemExit("Missing historical outcomes; no research performed")
    report = assess(history.to_dict("records"), pd.Timestamp.now(tz="UTC"), args.days)
    report["history_sha256"] = hashlib.sha256(raw).hexdigest()
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, allow_nan=False, indent=2))
    tmp.replace(path)
    print("ML_LAB", {s: r["status"] for s,r in report["sports"].items()})
    if not any(r["scored_games"] for r in report["sports"].values()):
        raise SystemExit("No eligible scored games; research not validated")


if __name__ == "__main__":
    main()
