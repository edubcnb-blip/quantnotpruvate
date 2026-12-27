"""Offline sports guide extensions to ML Lab. Never imported by production."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

VERSION = "sports_guide_lab_v1"
LEAD = pd.Timedelta(hours=1)
MIN_TRAIN = 80


def timestamp(value):
    t = pd.Timestamp(value)
    if pd.isna(t) or t.tzinfo is None:
        raise ValueError("Explicit timezone required")
    return t.tz_convert("UTC")


def finite(value, minimum=None):
    n = float(value)
    if not math.isfinite(n) or (minimum is not None and n < minimum):
        raise ValueError("Invalid numeric observation")
    return n


def validate_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Nonempty string identity required")
    return value


def outcomes(rows, keys, as_of):
    """Use exact identities; reject duplicate or inconsistent final records."""
    records = []
    seen = set()
    for row in rows:
        r = dict(row)
        key = tuple(validate_id(r[k]) for k in keys)
        if key in seen:
            raise ValueError(f"Duplicate identity: {key}")
        seen.add(key)
        r["start_utc"] = timestamp(r["start_utc"])
        r["observed_utc"] = timestamp(r["observed_utc"])
        if r["observed_utc"] <= r["start_utc"]:
            raise ValueError("Final observation must be after game start")
        if r["observed_utc"] <= as_of:
            records.append(r)
    return sorted(records, key=lambda r: r["start_utc"])


def nba_backtest(appearances, projections, as_of):
    """Only independently recorded pregame minutes; no actual-minute fallback."""
    as_of = timestamp(as_of)
    games = outcomes(appearances, ("game_id", "player_id"), as_of)
    by_player = defaultdict(list)
    for r in games:
        r["minutes"] = finite(r["minutes"], 0)
        r["points"] = finite(r["points"], 0)
        if r["minutes"] == 0 and r["points"] != 0:
            raise ValueError("Nonappearance cannot have points")
        by_player[r["player_id"]].append(r)
    forecasts = {}
    for p in projections:
        key = (validate_id(p["game_id"]), validate_id(p["player_id"]))
        t = timestamp(p["observed_utc"])
        projected = finite(p["projected_minutes"], 0)
        if projected > 70:
            raise ValueError("Implausible projected minutes")
        if t > as_of:
            continue
        # Multiple timestamped versions are allowed; choose latest eligible below.
        forecasts.setdefault(key, [])
        forecasts[key].append((t, projected))
    baseline_error, candidate_error = [], []
    missing_projection = missing_history = 0
    eligible = 0
    for r in games:
        if r["minutes"] == 0:
            continue
        eligible += 1
        cutoff = r["start_utc"] - LEAD
        past = [g for g in by_player[r["player_id"]]
                if g["start_utc"] < cutoff and g["observed_utc"] <= cutoff and g["minutes"] > 0][-10:]
        pp = [p for p in forecasts.get((r["game_id"], r["player_id"]), []) if p[0] <= cutoff]
        if len(past) != 10:
            missing_history += 1
            continue
        if not pp:
            missing_projection += 1
            continue
        latest = max(p[0] for p in pp)
        values = {p[1] for p in pp if p[0] == latest}
        if len(values) != 1:
            raise ValueError("Conflicting projections at cutoff")
        minutes = values.pop()
        total_points = sum(g["points"] for g in past)
        total_minutes = sum(g["minutes"] for g in past)
        baseline_error.append(abs(total_points / 10 - r["points"]))
        candidate_error.append(abs(total_points / total_minutes * minutes - r["points"]))
    n = len(candidate_error)
    return dict(status="SCORED" if n else "INSUFFICIENT_HISTORY_OR_PROJECTIONS",
                eligible_appearances=eligible, scored=n, missing_history=missing_history,
                missing_pregame_minutes=missing_projection,
                coverage=n/eligible if eligible else 0.,
                last10_points_mae=float(np.mean(baseline_error)) if n else None,
                last10_rate_x_projected_minutes_mae=float(np.mean(candidate_error)) if n else None)


PBP_FIELDS = ["game_id", "play_id", "posteam", "play_type", "epa",
              "qb_scramble", "sack", "qb_kneel", "qb_spike"]


def epa_totals(plays):
    """Count sacks and scrambles as dropbacks; exclude nonplays, kneels, spikes."""
    seen, totals = set(), defaultdict(lambda: [0., 0, 0., 0])
    for p in plays:
        key = (validate_id(p["game_id"]), str(p["play_id"]))
        if key in seen:
            raise ValueError(f"Duplicate play: {key}")
        seen.add(key)
        if p["play_type"] not in ("pass", "run"):
            continue
        if any(pd.isna(p[f]) or p[f] not in (0, 1) for f in
               ("qb_scramble", "sack", "qb_kneel", "qb_spike")):
            raise ValueError("Unknown play flags")
        if p["qb_kneel"] or p["qb_spike"]:
            continue
        # Missing EPA or possession on qualifying plays invalidates the game;
        # dropping unknown plays would bias per-play averages.
        if pd.isna(p["epa"]) or pd.isna(p["posteam"]):
            raise ValueError("Missing EPA or possession in qualifying play")
        team = validate_id(p["posteam"])
        j = 0 if p["play_type"] == "pass" or p["sack"] or p["qb_scramble"] else 2
        a = totals[(p["game_id"], team)]
        a[j] += finite(p["epa"])
        a[j+1] += 1
    return totals


def nfl_examples(games, plays, as_of):
    """Last four observed completed games within the same NFL season."""
    as_of = timestamp(as_of)
    games = outcomes(games, ("game_id",), as_of)
    ids = {g["game_id"] for g in games if g.get("pbp_complete") is True}
    totals = epa_totals(p for p in plays if p["game_id"] in ids)
    by_team = defaultdict(list)
    for g in games:
        if type(g["season"]) is not int or not 1999 <= g["season"] <= 2100:
            raise ValueError("Invalid season")
        if str(g["home_team"]) == str(g["away_team"]):
            raise ValueError("Invalid matchup")
        for role in ("home", "away"):
            team = validate_id(g[f"{role}_team"])
            by_team[(g["season"], team)].append(g)
        g["home_score"] = finite(g["home_score"], 0)
        g["away_score"] = finite(g["away_score"], 0)
    examples = []
    ties = missing = 0
    season_counts = defaultdict(lambda: {"decisive": 0, "feature_eligible": 0})
    for g in games:
        if g["home_score"] == g["away_score"]:
            ties += 1
            continue
        season_counts[g["season"]]["decisive"] += 1
        cutoff = g["start_utc"] - LEAD
        features = []
        for role in ("home", "away"):
            team = g[f"{role}_team"]
            past = [p for p in by_team[(g["season"], team)]
                    if p["start_utc"] < cutoff and p["observed_utc"] <= cutoff][-4:]
            if len(past) != 4 or any((p["game_id"], team) not in totals for p in past):
                break
            a = np.sum([totals[(p["game_id"], team)] for p in past], axis=0)
            if a[1] == 0 or a[3] == 0:
                break
            features.extend([a[0]/a[1], a[2]/a[3]])
        if len(features) != 4:
            missing += 1
            continue
        season_counts[g["season"]]["feature_eligible"] += 1
        examples.append(dict(game_id=g["game_id"], season=g["season"], cutoff=cutoff,
                             observed=g["observed_utc"], x=features,
                             y=int(g["home_score"] > g["away_score"])))
    return examples, dict(final_games=len(games), ties_excluded=ties, missing_features=missing, per_season=dict(season_counts))


def nfl_backtest(games, plays, as_of, holdout_season):
    rows, counts = nfl_examples(games, plays, as_of)
    test = [r for r in rows if r["season"] == holdout_season]
    # One frozen fit on earlier seasons, only labels known before the first test prediction.
    start = min((r["cutoff"] for r in test), default=None)
    train = [r for r in rows if r["season"] < holdout_season and start is not None and
             r["cutoff"] < start and r["observed"] <= start]
    denominator = counts["per_season"].get(holdout_season, {}).get("decisive", 0)
    report = dict(**counts, status="INSUFFICIENT_HISTORY", holdout_season=holdout_season,
                  holdout_decisive_games=denominator, coverage=0.,
                  training_games=len(train), feature_eligible_holdout=len(test), scored=0,
                  candidate=None, baseline=None, baseline_is_production_champion=False,
                  latest_training_observation_utc=None)
    if not test or len(train) < MIN_TRAIN or {r["y"] for r in train} != {0,1}:
        return report
    x, y = np.array([r["x"] for r in train]), np.array([r["y"] for r in train])
    xt, yt = np.array([r["x"] for r in test]), np.array([r["y"] for r in test])
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
    prob = model.fit(x, y).predict_proba(xt)[:, 1]
    prior = np.repeat(float(y.mean()), len(yt))
    def metrics(p):
        return dict(log_loss=float(log_loss(yt, p, labels=[0,1])),
                    brier=float(brier_score_loss(yt, p)),
                    accuracy=float(np.mean((p >= .5) == yt)), samples=len(yt))
    report.update(status="SCORED", scored=len(test), coverage=len(test)/denominator, candidate=metrics(prob),
                  baseline=metrics(prior),
                  latest_training_observation_utc=max(r["observed"] for r in train).isoformat())
    return report


def read_json(path):
    raw = Path(path).read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of", required=True, help="UTC timestamp with timezone")
    p.add_argument("--nba-json", help="Authorized local appearances and projected minutes")
    p.add_argument("--nba-authorized", action="store_true", help="Confirm rights for intended use")
    p.add_argument("--nfl-games", help="Local JSON finalized game records including observed timestamp")
    p.add_argument("--nfl-pbp", nargs="+", help="Local nflverse CSV or CSV.GZ files")
    p.add_argument("--holdout-season", type=int)
    args = p.parse_args()
    if args.nba_json and not args.nba_authorized:
        p.error("NBA data rights must be confirmed; no NBA.com feed acquisition")
    if any((args.nfl_games, args.nfl_pbp, args.holdout_season)) and not all(
            (args.nfl_games, args.nfl_pbp, args.holdout_season)):
        p.error("NFL requires game metadata, PBP files and holdout season")
    if not args.nba_json and not args.nfl_games:
        p.error("Supply at least one experiment input")
    now = timestamp(args.as_of)
    report = dict(version=VERSION, mode="TRACK_ONLY", promotion="NOT_AUTHORIZED",
                  scope="OFFLINE_INPUT_TIMESTAMPS_REQUIRED", as_of=now.isoformat(),
                  provider_requests=0, input_sha256={}, experiments={})
    if args.nba_json:
        data, digest = read_json(args.nba_json)
        report["input_sha256"]["nba"] = digest
        report["experiments"]["nba"] = nba_backtest(data["appearances"], data["projections"], now)
    if args.nfl_games:
        games, digest = read_json(args.nfl_games)
        report["input_sha256"]["nfl_games"] = digest
        plays = []
        for i, path in enumerate(args.nfl_pbp):
            plays.extend(pd.read_csv(Path(path), usecols=PBP_FIELDS,
                         dtype={"game_id":str, "play_id":str, "posteam":str}).to_dict("records"))
            report["input_sha256"][f"nfl_pbp_{i}"] = file_hash(path)
        report["nfl_attribution"] = "nflverse / nflfastR, CC BY 4.0; modified to four-game EPA summaries"
        report["experiments"]["nfl"] = nfl_backtest(games, plays, now, args.holdout_season)
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0 if all(r["status"] == "SCORED" for r in report["experiments"].values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
