"""Public historical results, from recorded pregame snapshots and official finals only."""
import json
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from totals_engine import timestamp, number, grade_prediction, MARKETS, matching_event, event_start_key, identity_value

ET = ZoneInfo("America/New_York")
def day(value):
    t = timestamp(value)
    return t.astimezone(ET).date() if t else None

def publish_history(history, predictions, now, root=Path(".")):
    root = Path(root)
    path = root / "public" / "historical_results.json"
    prior = json.loads(path.read_text()) if path.exists() else {"games": [], "segments": []}
    games = {(r["sport"], str(r["event_id"])): r for r in prior["games"]}
    segments = {(*event_start_key(r), r["market"], r["model_version"]): r for r in prior["segments"]}
    cutoff = now.astimezone(ET).date() - timedelta(days=2)
    for g in history:
        start = timestamp(g.get("date"))
        h, a = number(g.get("home_score")), number(g.get("away_score"))
        if not start or start >= now or day(start) < cutoff or h is None or a is None:
            continue
        if g.get("sport") not in MARKETS or not isinstance(g.get("home"), str) or not isinstance(g.get("away"), str):
            continue
        k = (g["sport"], str(g["event_id"]))
        games[k] = dict(sport=k[0], event_id=k[1], id=k[1], start_utc=start.isoformat(),
                        home=g["home"], away=g["away"], home_id=identity_value(g.get("home_id")) or None, away_id=identity_value(g.get("away_id")) or None, home_score=h, away_score=a, state="post",
                        segments={m: number(g.get(m)) for m in MARKETS[k[0]]}, source="ESPN final scoreboard")
    # Recover previously captured segment calls from immutable daily report slots.
    candidates = list(predictions)
    for archive in sorted((root/"research_state"/"daily_reports").glob("*.json")):
        for report in json.loads(archive.read_text()).get("reports", []):
            captured = timestamp(report.get("captured_utc"))
            if report.get("status") != "RECORDED" or not captured:
                continue
            for g in report.get("games", []):
                start = timestamp(g.get("start_utc"))
                if not start or not captured < start or captured > now:
                    continue
                for t in g.get("totals", []):
                    candidates.append(dict(t, sport=g["sport"], event_id=g["event_id"], home=g["home"], away=g["away"], home_id=g.get("home_id"), away_id=g.get("away_id"),
                                           start_utc=g["start_utc"], prediction_utc=captured.isoformat(), model_version="totals_baseline_v1"))
    for r in sorted(candidates, key=lambda r: str(r.get("prediction_utc"))):
        stamp, start = timestamp(r.get("prediction_utc")), timestamp(r.get("start_utc"))
        market, sport = r.get("market"), r.get("sport")
        estimate, line = number(r.get("projected_total")), number(r.get("line"))
        if not stamp or not start or not stamp < start or stamp > now or market == "totals" or market not in MARKETS.get(sport, {}) or estimate is None:
            continue
        k = (*event_start_key(r), market, str(r.get("model_version","totals_baseline_v1")))
        row = segments.setdefault(k, dict(sport=sport, event_id=k[1], market=market, model_version=k[4], home=r["home"], away=r["away"], home_id=identity_value(r.get("home_id")) or None, away_id=identity_value(r.get("away_id")) or None,
             start_utc=start.isoformat(), prediction_utc=stamp.isoformat(), projected_total=estimate, selection=None, line=None, result="PENDING", actual_total=None))
        if matching_event(row,r) and row["selection"] is None and market != "totals_h2" and r.get("selection") in ("OVER","UNDER") and line and r.get("status")=="RESEARCH_LEAN":
            row.update(selection=r["selection"], line=line, line_prediction_utc=stamp.isoformat(),line_updated_utc=identity_value(r.get("line_updated_utc")) or None)
    actuals = {(g["sport"], str(g["event_id"])):g for g in history}
    for k, row in segments.items():
        g = actuals.get(k[:2])
        if not g:
            if row.get("result") in ("WIN","LOSS","PUSH","NO_CALL") and not row.get("final_identity_verified"):
                row.setdefault("previous_grade",{"result":row["result"],"actual_total":row.get("actual_total")})
                row.update(result="PENDING",actual_total=None,grading_reason="LEGACY_FINAL_UNVERIFIED")
            continue
        if not timestamp(g.get("date")) or timestamp(g["date"]) >= now:
            continue
        if not matching_event(row,g,allow_reversed=True):
            if row.get("actual_total") is not None:
                row.setdefault("previous_grade",{"result":row["result"],"actual_total":row.get("actual_total")})
            row.update(result="PENDING",actual_total=None,final_identity_verified=False,grading_reason="FINAL_IDENTITY_UNVERIFIED")
            continue
        actual = number(g.get(row["market"]))
        if actual is None:
            if row["actual_total"] is None:
                row["result"]="UNAVAILABLE"
            continue
        row.update(actual_total=actual, result=grade_prediction(row,g) or "NO_CALL",final_identity_verified=True,final_start_utc=event_start_key(g)[2],grading_reason=None)
    payload = {"mode":"TRACK_ONLY","timezone":"America/New_York","generated_utc":now.isoformat(),
               "games":sorted(games.values(),key=lambda r:r["start_utc"],reverse=True),
               "segments":sorted(segments.values(),key=lambda r:r["start_utc"],reverse=True)}
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, allow_nan=False, separators=(",",":")))
    tmp.replace(path)
    return payload
