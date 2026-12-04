# OMNIQUANT v2.2 — DAILY EXECUTION
# No retraining. TRACK_ONLY.

import pandas as pd
import numpy as np
import requests
import sqlite3
import zipfile
import joblib
import io
import json

from pathlib import Path



ROOT = Path("backend_state")
NOW = pd.Timestamp.now(tz="UTC")
OUT = ROOT / "daily_engine" / NOW.strftime(
    "%Y%m%d_%H%M%S_%f"
)
OUT.mkdir(parents=True, exist_ok=True)

print("OMNIQUANT v2.2")
print("MODE: TRACK_ONLY")

# 1. LOAD TRAINED MODELS

MODELS = {}

archive = next(
    Path(".").glob("models.zip")
)

with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        if name.endswith(".joblib"):
            MODELS[Path(name).stem] = joblib.load(
                io.BytesIO(z.read(name))
            )

print("Models loaded:", len(MODELS))

# 2. LOAD HISTORICAL DATABASE

history_path = ROOT / "history.csv"
history = pd.read_csv(history_path, dtype={"home_id":str,"away_id":str,"event_id":str}) if history_path.exists() else pd.DataFrame(columns=["sport","event_id","date","home_id","away_id","home_score","away_score"])
history["date"] = pd.to_datetime(history.date, utc=True)

# 3. RETRIEVE UPCOMING GAMES AND RESULTS

SPORTS = {
    "NBA": "basketball/nba",
    "NCAAB": "basketball/mens-college-basketball",
    "NCAAF": "football/college-football",
    "NFL": "football/nfl",
    "NHL": "hockey/nhl"
}

events = {}
health = []
session = requests.Session()

days = pd.date_range(
    NOW.floor("D") - pd.Timedelta(days=120 if history.empty else 7),
    NOW.floor("D") + pd.Timedelta(days=2)
)

for sport, path in SPORTS.items():
    print("Retrieving:", sport)

    for day in days:
        try:
            url = (
                "https://site.api.espn.com/"
                f"apis/site/v2/sports/{path}/scoreboard"
            )

            params = {
                "dates": day.strftime("%Y%m%d"),
                "limit": 1000
            }

            if sport in ["NCAAB", "NCAAF"]:
                params["groups"] = 50

            response = session.get(
                url, params=params, timeout=15
            )
            response.raise_for_status()

            payload = response.json()

            for e in payload["events"]:
                events[(sport, str(e["id"]))] = e

            health.append({
                "sport": sport,
                "date": str(day.date()),
                "status": "OK"
            })

        except Exception as exc:
            health.append({
                "sport": sport,
                "date": str(day.date()),
                "status": str(exc)
            })

upcoming = []
finals = []
skipped = []

for (sport, eid), e in events.items():
    try:
        start = pd.to_datetime(e["date"], utc=True)

        status = e["status"]["type"]

        teams = {
            t["homeAway"]: t
            for t in e["competitions"][0]["competitors"]
        }

        h, a = teams["home"], teams["away"]

        row = {
            "sport": sport,
            "event_id": eid,
            "date": start,
            "home_id": str(h["team"]["id"]),
            "away_id": str(a["team"]["id"]),
            "home": h["team"]["displayName"],
            "away": a["team"]["displayName"]
        }

        if status.get("completed") is True:
            finals.append(row | {
                "home_score": float(h["score"]),
                "away_score": float(a["score"])
            })

        elif status.get("state") == "pre" and start > NOW:
            upcoming.append(row)

    except Exception as exc:
        skipped.append({
            "event_id": eid,
            "reason": str(exc)
        })

print("Upcoming games:", len(upcoming))
print("Completed games retrieved:", len(finals))

# 4. REFRESH HISTORICAL DATA

history = pd.concat(
    [history, pd.DataFrame(finals)],
    ignore_index=True
)

for c in ["home_id", "away_id", "event_id"]:
    history[c] = history[c].astype(str)

history = history.drop_duplicates(
    ["sport", "event_id"], keep="last"
).sort_values("date")

if not any(h["status"] == "OK" for h in health):
    raise RuntimeError("All ESPN requests failed")
history.to_csv(history_path,index=False)

# Match v1.6 expanding-history feature logic.
# Preserve the original 24-hour embargo.

def team_stats(sport, team, cutoff):
    d = history[
        (history.sport == sport) &
        (history.date <= cutoff) &
        (
            (history.home_id == team) |
            (history.away_id == team)
        )
    ]

    if len(d) == 0:
        return 0.5, 0.0, 0

    home = d.home_id == team

    scored = np.where(
        home, d.home_score, d.away_score
    )

    allowed = np.where(
        home, d.away_score, d.home_score
    )

    return (
        float(np.mean(scored > allowed)),
        float(np.mean(scored - allowed)),
        len(d)
    )

# 5. GENERATE PREDICTIONS

PRIMARY = {
    "NBA": "LR",
    "NCAAB": "RF",
    "NCAAF": "RF",
    "NFL": "RF",
    "NHL": "RF"
}

rows = []

for game in upcoming:

    sport = game["sport"]
    cutoff = NOW - pd.Timedelta(hours=24)

    hw, hm, hn = team_stats(
        sport, game["home_id"], cutoff
    )

    aw, am, an = team_stats(
        sport, game["away_id"], cutoff
    )

    if min(hn, an) < 3:
        skipped.append({
            "event_id": game["event_id"],
            "reason": "Insufficient team history"
        })
        continue

    x = {
        "hw": hw, "aw": aw,
        "hm": hm, "am": am,
        "hd": hw-aw, "md": hm-am,
        "hn": hn, "an": an
    }

    probabilities = {}

    for algorithm in ["LR", "RF"]:
        key = f"{sport}_{algorithm}"

        if key not in MODELS:
            continue

        bundle = MODELS[key]
        model = bundle["model"]

        X = pd.DataFrame(
            [x], columns=bundle["features"]
        )

        classes = list(model.classes_)

        probabilities[algorithm] = float(
            model.predict_proba(X)[0, classes.index(1)]
        )

    primary = PRIMARY[sport]

    if primary not in probabilities:
        continue

    p = probabilities[primary]

    stamp = pd.Timestamp.now(tz="UTC")

    if stamp >= game["date"]:
        continue

    rows.append({
        **game,
        "start_utc": game["date"],
        "prediction_utc": stamp,
        "predicted_winner": (
            game["home"] if p >= 0.5 else game["away"]
        ),
        "home_probability": p,
        "away_probability": 1-p,
        "confidence": max(p, 1-p),
        "LR_home": probabilities.get("LR"),
        "RF_home": probabilities.get("RF"),
        "model": primary,
        "model_version": "v1.6_raw",
        "mode": "TRACK_ONLY"
    })

columns = [
    "sport", "event_id", "start_utc",
    "prediction_utc", "home", "away",
    "predicted_winner", "home_probability",
    "away_probability", "confidence",
    "LR_home", "RF_home", "model",
    "model_version", "mode"
]

predictions = pd.DataFrame(rows).reindex(
    columns=columns
).sort_values("confidence", ascending=False)

predictions.to_csv(
    OUT / "live_predictions.csv", index=False
)

# 6. GRADE PREVIOUS PREDICTIONS

logs = []

for path in (ROOT / "daily_engine").glob(
    "*/live_predictions.csv"
):
    logs.append(pd.read_csv(
        path, dtype={"event_id": str}
    ))

ledger = pd.concat(logs, ignore_index=True)

for c in ["prediction_utc", "start_utc"]:
    ledger[c] = pd.to_datetime(
        ledger[c], utc=True, errors="coerce"
    )

ledger = ledger[
    ledger.prediction_utc < ledger.start_utc
].sort_values("prediction_utc").drop_duplicates(
    ["sport", "event_id", "model_version"]
)

results = history[[
    "sport", "event_id",
    "home_score", "away_score"
]].drop_duplicates(["sport", "event_id"])

graded = ledger.merge(
    results, on=["sport", "event_id"]
)

graded = graded[
    graded.home_score != graded.away_score
].copy()

graded["actual_home_win"] = (
    graded.home_score > graded.away_score
).astype(int)

graded["correct"] = (
    (graded.home_probability >= 0.5).astype(int)
    == graded.actual_home_win
)

graded.to_csv(OUT / "graded.csv", index=False)
ledger.to_csv(OUT / "ledger.csv", index=False)

pd.DataFrame(health).to_csv(
    OUT / "api_health.csv", index=False
)

pd.DataFrame(skipped).to_csv(
    OUT / "skipped.csv", index=False
)

# Publish separate endpoint; do not overwrite existing live-feed payload.
public = Path("public")
public.mkdir(exist_ok=True)
payload = {"project":"OmniQuant","mode":"TRACK_ONLY","generated_utc":NOW.isoformat(),"prediction_count":len(predictions),"predictions":json.loads(predictions.to_json(orient="records",date_format="iso")),"graded_count":len(graded),"accuracy":float(graded.correct.mean()) if len(graded) else None,"feed_health":health,"skipped":skipped}
(public / "model_predictions.json").write_text(json.dumps(payload,indent=2,allow_nan=False))

# 7. EXPANDED TEAM STATISTICS

def expanded_stats(sport, team):
    d = history[
        (history.sport == sport) &
        (history.date < NOW) &
        ((history.home_id == team) |
         (history.away_id == team))
    ].sort_values("date")

    if d.empty:
        return {"games": 0}

    home = d.home_id == team
    scored = np.where(home, d.home_score, d.away_score)
    allowed = np.where(home, d.away_score, d.home_score)
    wins = scored > allowed

    streak = 0
    for win in wins[::-1]:
        if win != wins[-1]:
            break
        streak += 1

    return {
        "games": len(d),
        "win_pct": float(wins.mean()),
        "last_5_win_pct": float(wins[-5:].mean()),
        "last_10_win_pct": float(wins[-10:].mean()),
        "avg_scored": float(scored.mean()),
        "avg_allowed": float(allowed.mean()),
        "avg_margin": float((scored-allowed).mean()),
        "home_win_pct": float(wins[home].mean()) if home.any() else None,
        "away_win_pct": float(wins[~home].mean()) if (~home).any() else None,
        "streak": ("W" if wins[-1] else "L") + str(streak),
        "hours_since_last_start": round(
            (NOW-d.date.iloc[-1]).total_seconds()/3600, 1
        )
    }

expanded = []

for game in upcoming:
    expanded.append({
        **game,
        "date": game["date"].isoformat(),
        "home_stats": expanded_stats(
            game["sport"], game["home_id"]
        ),
        "away_stats": expanded_stats(
            game["sport"], game["away_id"]
        )
    })

(public / "expanded_stats.json").write_text(
    json.dumps({
        "generated_utc": NOW.isoformat(),
        "mode": "TRACK_ONLY",
        "games": expanded
    }, indent=2, allow_nan=False)
)

print("Expanded statistics:", len(expanded))
