# OMNIQUANT — TOTAL AND INDEPENDENT OUTCOME RESEARCH
# No retraining. TRACK_ONLY.

import pandas as pd
import numpy as np
import requests
import json

from pathlib import Path
from totals_engine import final_segments, espn_totals, make_predictions, grade_prediction, MODEL_VERSION, matching_event
from totals_quotes import enrich_total_quotes
from outcome_engine import publish_outcomes
from results_ledger import compare_totals, summarize_totals
from pregame_context import scoreboard_context



ROOT = Path("backend_state")
NOW = pd.Timestamp.now(tz="UTC")
OUT = ROOT / "daily_engine" / NOW.strftime(
    "%Y%m%d_%H%M%S_%f"
)
OUT.mkdir(parents=True, exist_ok=True)

print("OMNIQUANT totals and outcome research")
print("MODE: TRACK_ONLY")

# 1. Totals baseline uses observed scores only; no model training.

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
event_observed = {}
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

            if sport == "NCAAB":
                params["groups"] = 50
            elif sport == "NCAAF":
                params["groups"] = 80

            response = session.get(
                url, params=params, timeout=15
            )
            response.raise_for_status()

            payload = response.json()

            observed_at = pd.Timestamp.now(tz="UTC").isoformat()
            for e in payload["events"]:
                events[(sport, str(e["id"]))] = e
                event_observed[(sport,str(e["id"]))] = observed_at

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
            "away": a["team"]["displayName"],
            "season": (e.get("season") or {}).get("year"),
            "neutral_site": e["competitions"][0].get("neutralSite") if isinstance(e["competitions"][0].get("neutralSite"),bool) else None
        }

        if status.get("completed") is True:
            finals.append(row | {
                "home_score": float(h["score"]),
                "away_score": float(a["score"]),
                **final_segments(sport, h, a)
            })

        elif status.get("state") == "pre" and start > NOW:
            upcoming.append(row | {"total_markets": espn_totals(sport, e["competitions"][0].get("odds", []), event_observed[(sport,eid)]),
                                   "scoreboard_context": scoreboard_context(sport,e,event_observed[(sport,eid)])})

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
# Repair only upcoming teams below the model minimum using a bounded free source.
from history_recovery import recover_history
def fetch_team_schedule(path, team):
    params = {"season": NOW.year - int(NOW.month < 8), "seasontype": 2} if path == "football/college-football" else {}
    response = session.get(f"https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{team}/schedule",
                           params=params, timeout=(3, 5))
    response.raise_for_status()
    return response.json()
recovered, recovery_health = recover_history(upcoming, history.to_dict("records"),
                                              NOW.to_pydatetime(), fetch_team_schedule)
if recovered:
    history = pd.concat([history, pd.DataFrame(recovered)], ignore_index=True)
    history["date"] = pd.to_datetime(history["date"], utc=True)
    history = history.drop_duplicates(["sport", "event_id"], keep="first").sort_values("date")
print("HISTORY_RECOVERY", json.dumps(recovery_health))
health.append({"source": "ESPN team schedule", "status": "RECOVERY", **recovery_health})
history.to_csv(history_path,index=False)

# 5. Odds-blind challenger research before the totals price-comparison stage.
# Existing sports data has already been collected, but no market fields enter these models.
intelligence = None
try:
    from intelligence_engine import build_intelligence
    from shadow_research import run_models
    from pregame_context import collect_near_term,read_cache,write_cache
    shadow_dir = ROOT / "shadow_research"
    history_rows = history.to_dict("records")
    sports_path = Path("public/sports.json")
    snapshot = json.loads(sports_path.read_text()) if sports_path.exists() else {}
    summary_cache = ROOT / "pregame_summary_cache.json"
    def request_summary(sport,event_id):
        response=session.get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORTS[sport]}/summary",
                             params={"event":event_id},timeout=(3,5))
        response.raise_for_status()
        return response.json()
    summary_records,summary_health=collect_near_term(upcoming,snapshot,read_cache(summary_cache),
        pd.Timestamp.now(tz="UTC"),request_summary,lambda:pd.Timestamp.now(tz="UTC"))
    write_cache(summary_cache,summary_records)
    # Reuse already-collected timestamps; no additional provider calls or model work.
    try:
        from audit_context import persist
        observations=[g.get("scoreboard_context") for g in upcoming]+list(summary_records.values())
        print("AUDIT_CONTEXT",persist(ROOT/"audit_context",observations))
    except Exception as exc:
        print("AUDIT_CONTEXT_CAPTURE_FAILED",type(exc).__name__)
    intelligence_now = pd.Timestamp.now(tz="UTC")
    shadow_summary = run_models(upcoming, history_rows, intelligence_now, shadow_dir)
    print("SHADOW_RESEARCH_SUMMARY", json.dumps(shadow_summary, allow_nan=False))
    shadow = json.loads((shadow_dir / "latest.json").read_text()).get("forecasts", [])
    ledger_path = Path("research_state/intelligence_ledger.json")
    previous = {"ledger": json.loads(ledger_path.read_text())} if ledger_path.exists() else None
    research = build_intelligence(upcoming, history_rows, intelligence_now, snapshot, shadow, previous,
                                  summary_records=summary_records)
    research["summary_health"]=summary_health
    print("PREGAME_EVIDENCE",json.dumps(research["validation_coverage"]),json.dumps(summary_health))
    ledger = research.pop("ledger")
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_ledger = ledger_path.with_suffix(".tmp")
    tmp_ledger.write_text(json.dumps(ledger, allow_nan=False))
    tmp_ledger.replace(ledger_path)
    intelligence = research
    print("INTELLIGENCE_RESEARCH", len(intelligence["predictions"]), "matchups;",
          len(ledger), "model ledger rows")
except Exception as exc:
    print("INTELLIGENCE_RESEARCH_FAILED", type(exc).__name__)
    # The archive forecast remains available; prior research is retained with its original timestamp.

# 6. Generate only combined game and segment totals.
# Additional provider segment lines are opt-in and capped; never consume quota after a known 401/429.
provider_health = {"status": "NOT_CHECKED"}
try:
    props_health = json.loads(Path("public/sports.json").read_text()).get("player_props_health", {})
except (OSError, ValueError):
    props_health = {}
if props_health.get("stopped_reason") in ("ODDS_HTTP_401", "ODDS_HTTP_429"):
    provider_health = {"status": props_health["stopped_reason"], "event_requests": 0}
else:
    provider_health = enrich_total_quotes(upcoming, session, pd.Timestamp.now(tz="UTC").to_pydatetime(), final_verification=True)
history_rows = history.to_dict("records")
totals_now = pd.Timestamp.now(tz="UTC")
rows = make_predictions(upcoming, history_rows, totals_now.to_pydatetime())

columns = ["sport","event_id","start_utc","prediction_utc","home","away","home_id","away_id","market","segment",
           "selection","projected_total","line","difference","home_sample","away_sample",
           "bookmaker","line_source","line_updated_utc","line_timestamp_basis","decimal_odds","status","model_version","mode"]
pd.DataFrame(rows,columns=columns).to_csv(OUT / "totals_predictions.csv", index=False)

# 6. Grade prior timestamped totals only; never mix previous winner-model accuracy.
logs = [pd.read_csv(p, dtype={"event_id":str,"home_id":str,"away_id":str}) for p in (ROOT / "daily_engine").glob("*/totals_predictions.csv")]
all_total_predictions = pd.concat(logs,ignore_index=True)
ledger = all_total_predictions.copy()
for c in ("prediction_utc","start_utc"):
    ledger[c] = pd.to_datetime(ledger[c],utc=True,errors="coerce")
ledger = ledger[(ledger.prediction_utc < ledger.start_utc) & ledger.selection.isin(["OVER","UNDER"])]
ledger = ledger.sort_values("prediction_utc").drop_duplicates(["sport","event_id","start_utc","market","model_version"],keep="first")
actuals = {(r["sport"],str(r["event_id"])):r for r in history_rows}
graded=[]
for row in ledger.to_dict("records"):
    actual=actuals.get((row["sport"],str(row["event_id"])))
    if actual and matching_event(row,actual,allow_reversed=True):
        result=grade_prediction(row,actual)
        if result:
            graded.append(dict(row,result=result))
pd.DataFrame(graded,columns=columns+["result"]).to_csv(OUT / "totals_graded.csv",index=False)
ledger.to_csv(OUT / "totals_ledger.csv",index=False)
wins=sum(r["result"]=="WIN" for r in graded)
losses=sum(r["result"]=="LOSS" for r in graded)
pushes=sum(r["result"]=="PUSH" for r in graded)
pd.DataFrame(health).to_csv(OUT / "api_health.csv", index=False)
pd.DataFrame(skipped).to_csv(OUT / "skipped.csv", index=False)
public=Path("public")
public.mkdir(exist_ok=True)
payload={"project":"OmniQuant","mode":"TRACK_ONLY","market_scope":"GAME_TOTALS_ONLY",
         "model_version":MODEL_VERSION,"generated_utc":totals_now.isoformat(),"prediction_count":len(rows),
         "predictions":rows,"graded_count":wins+losses+pushes,"push_count":pushes,
         "accuracy":wins/(wins+losses) if wins+losses else None,
         "total_market_health":provider_health,"feed_health":health,"skipped":skipped}
# Recover the immutable full-game score projection and O/U call ledger, also
# when an earlier cache is missing. No line is needed for score-error grading.
previous_path=public/"model_predictions.json"
previous=json.loads(previous_path.read_text()).get("total_results",[]) if previous_path.exists() else []
total_results=compare_totals(all_total_predictions.to_dict("records"),history_rows,totals_now.to_pydatetime(),previous)
payload["total_results"]=total_results
payload["full_game_results"]=summarize_totals(total_results)
(ROOT/"total_results.json").write_text(json.dumps(total_results,allow_nan=False))
print("FULL_GAME_TOTAL_RESULTS",json.dumps(payload["full_game_results"],allow_nan=False))
(public/"model_predictions.json").write_text(json.dumps(payload,indent=2,allow_nan=False))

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

# 8. Separate uncalibrated team-outcome research snapshot and immutable grade ledger.
# A reviewed, version-scoped approval file is absent until the prospective gate
# passes. Preserve independent incumbent observations if v4 routing is enabled.
approval_path=Path("v4_promotion.json")
shadow_predictions=[]
def reviewed_v4(predictions):
    observed=pd.Timestamp.now(tz="UTC")
    shadow_predictions.extend(dict(r,observed_utc=observed.isoformat()) for r in predictions)
    try:
        from adaptive_v4 import production_transform
        return production_transform(upcoming,history_rows,predictions,observed,ROOT,
                                    Path("v4_models/bundle.joblib"),approval_path)
    except Exception as exc:
        print("V4_PRODUCTION_FALLBACK",type(exc).__name__)
        return predictions

outcomes = publish_outcomes(upcoming, history_rows, NOW, Path("models.zip"), public/"outcome_predictions.json",
                            intelligence=intelligence,forecast_transform=reviewed_v4 if approval_path.is_file() else None)
print("Outcome research forecasts:", outcomes["prediction_count"], "model count:", outcomes["model_count"])
# Shadow grading always compares against the independent incumbent.
try:
    from adaptive_v4 import run as run_v4
    shadow={"predictions":shadow_predictions} if shadow_predictions else outcomes
    v4=run_v4(upcoming,history_rows,shadow,pd.Timestamp.now(tz="UTC"),ROOT,Path("v4_models/bundle.joblib"),
              production_selected=sum(r.get("model")=="V4_ADAPTIVE" and r.get("status")=="RESEARCH_FORECAST"
                                      for r in outcomes["predictions"]))
    print("V4_SHADOW",json.dumps(v4,allow_nan=False))
except Exception as exc:
    print("V4_SHADOW_FAILED",type(exc).__name__)


# Persist actual finals and recorded pregame segment research across ET dates.
from historical_results import publish_history
history_snapshot = publish_history(history_rows, all_total_predictions.to_dict("records"), totals_now.to_pydatetime())
print("HISTORICAL_RESULTS", len(history_snapshot["games"]), len(history_snapshot["segments"]))

