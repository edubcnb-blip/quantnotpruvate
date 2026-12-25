"""Daily immutable pregame snapshots, in America/New_York. No external requests."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
SLOTS = (12, 14, 17)
GRACE = timedelta(minutes=59)
MAX_AGE = timedelta(minutes=30)
SPORTS = {"NBA", "NFL", "NHL", "NCAAB", "NCAAF"}


def stamp(value):
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return t if t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def fresh(value, now):
    t = stamp(value)
    return t is not None and timedelta(0) <= now-t <= MAX_AGE


def key(row, expanded=False):
    try:
        t = stamp(row.get("start" if expanded else "start_utc"))
        return (row["sport"], str(row["id" if expanded else "event_id"]), t,
                row["teams"]["home"]["name"] if expanded else row["home"],
                row["teams"]["away"]["name"] if expanded else row["away"])
    except (KeyError, TypeError):
        return None


def upcoming(row, now, day):
    k = key(row)
    return k is not None and k[0] in SPORTS and k[2] is not None and k[2] > now and k[2].astimezone(ET).date() == day


def forecast_valid(row, now):
    t = stamp(row.get("prediction_utc"))
    start = stamp(row.get("start_utc"))
    return t is not None and start is not None and t <= now < start and fresh(row.get("prediction_utc"), now)


def read(path):
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def save(path, payload):
    encoded = json.dumps(payload, indent=2, allow_nan=False) + "\n"
    if path.exists() and path.read_text() == encoded:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(encoded)
    tmp.replace(path)


def capture(outcomes, totals, sports, now, target, earlier):
    intel = outcomes.get("intelligence", {})
    sources = {"team_outcomes": outcomes.get("generated_utc"), "challengers": intel.get("generated_utc"),
               "totals": totals.get("generated_utc"), "player_and_schedule": sports.get("updated_utc")}
    coverage = {name: {"observed_utc": t, "fresh": fresh(t,now)} for name,t in sources.items()}
    primary = coverage["team_outcomes"]["fresh"] and outcomes.get("scope") == "TEAM_OUTCOME_RESEARCH"
    challenger = coverage["challengers"]["fresh"]
    total_ok = coverage["totals"]["fresh"]
    sport_ok = coverage["player_and_schedule"]["fresh"]
    rows, seen = [], set()
    cidx = {key(r): r for r in intel.get("predictions", []) if forecast_valid(r, now)} if challenger else {}
    tidx = {}
    if total_ok:
        for r in totals.get("predictions", []):
            if forecast_valid(r, now):
                tidx.setdefault(key(r), []).append(r)
    pidx = {key(r, True): r for r in sports.get("games", [])} if sport_ok else {}
    previous = {key(r):r for r in earlier.get("games", [])}
    if primary:
        for r in outcomes.get("predictions", []):
            if not upcoming(r, now, target.date()) or not forecast_valid(r, now):
                continue
            k = key(r)
            if k in seen:
                continue
            seen.add(k)
            c, p = cidx.get(k, {}), pidx.get(k, {})
            # Do not join data if event identity, sides or scheduled start changed.
            w = r.get("predicted_winner") if r.get("status") == "RESEARCH_FORECAST" else None
            if w not in (r["home"],r["away"]):
                w = None
            v = c.get("validation", {})
            prev = previous.get(k, {})
            history = p.get("player_history_research", {})
            p_rows = history.get("rows", []) if fresh(history.get("generated_utc"), now) else []
            rows.append({**{f:r.get(f) for f in ("sport","event_id","home","away","start_utc","prediction_utc","model","status","reason")},
                "research_winner":w,"raw_home_probability":r.get("raw_home_probability") if w else None,
                "challenger_winner":c.get("research_winner"),"model_agreement":c.get("direction_agreement"),
                "model_spread":c.get("model_spread"),"grade":"PASS","evidence_status":v.get("status","UNAVAILABLE"),
                "previous_winner":prev.get("research_winner"),
                "winner_changed":bool(w and prev.get("research_winner") and w != prev["research_winner"]),
                "totals":[{f:t.get(f) for f in ("market","segment","projected_total","line","selection","line_source","status")} for t in tidx.get(k,[])],
                "player_research_count":len(p_rows),
                "player_research":[{f:x.get(f) for f in ("player","market","projected_stat","sample_games","participation")} for x in p_rows],
                "recorded_player_offers":len(p.get("player_props",[])),"independent_schedule_check":p.get("independent_schedule_check")})
    rows.sort(key=lambda r:(r["start_utc"],r["sport"],r["event_id"]))
    return {"slot":target.strftime("%H:%M"),"scheduled_utc":target.astimezone(timezone.utc).isoformat(),
            "captured_utc":now.isoformat(),"delay_minutes":round((now-target).total_seconds()/60,1),
            "status":"RECORDED" if primary else "SOURCE_UNAVAILABLE",
            "scope":"SAME_EASTERN_DATE_UPCOMING_ONLY","sources":coverage,
            "eligible_games":len(rows),"forecasts":sum(bool(r["research_winner"]) for r in rows),
            "winner_changes":sum(r["winner_changed"] for r in rows),
            "free_source_health":sports.get("free_source_health",{}) if sport_ok else {},
            "verification":{"props":{f:sports.get("player_props_health",{}).get(f) for f in ("upstream_requests","last_guard_reason","verification_policy","checked_utc")},
                            "totals":{f:totals.get("total_market_health",{}).get(f) for f in ("upstream_requests","status","verification_policy")}},
            "games":rows}


def publish(root=Path("."), now=None):
    root = Path(root)
    now = now or datetime.now(timezone.utc)
    day = now.astimezone(ET).date()
    archive = root/"research_state"/"daily_reports"/(day.isoformat()+".json")
    stored = read(archive)
    if stored and (stored.get("date") != day.isoformat() or not isinstance(stored.get("reports"),list)):
        raise ValueError("Invalid prior daily report archive")
    completed = {r["slot"]:r for r in stored.get("reports",[]) if r["status"] in ("RECORDED","MISSED")}
    public = root/"public"
    # Carry the previous displayed day's missed slots into durable storage.
    # Never synthesize forecasts or claim when an absent run would have occurred.
    previous = read(public/"daily_reports.json")
    previous_day = previous.get("date")
    if previous_day:
        prior_day = datetime.fromisoformat(previous_day).date()
        if previous_day != prior_day.isoformat():
            raise ValueError("Invalid previous report date")
    if previous_day and prior_day < day:
        prior_path = root/"research_state"/"daily_reports"/(previous_day+".json")
        prior_archive = read(prior_path)
        prior_records = {r["slot"]:r for r in previous.get("reports",[]) if r["status"]=="RECORDED"}
        prior_records.update({r["slot"]:r for r in prior_archive.get("reports",[]) if r["status"]=="RECORDED"})
        for hour in SLOTS:
            target = datetime(prior_day.year,prior_day.month,prior_day.day,hour,tzinfo=ET)
            label = target.strftime("%H:%M")
            if label not in prior_records:
                existing = next((r for r in prior_archive.get("reports",[]) if r["slot"] == label and r["status"] == "MISSED"), None)
                prior_records[label] = existing or {"slot":label,"scheduled_utc":target.astimezone(timezone.utc).isoformat(),
                    "status":"MISSED","missed_observed_utc":now.isoformat(),"games":[]}
        save(prior_path,{"date":previous_day,"timezone":"America/New_York","mode":"TRACK_ONLY",
                         "reports":[prior_records[label] for label in sorted(prior_records)]})
    slots = []
    for hour in SLOTS:
        target = datetime(day.year,day.month,day.day,hour,tzinfo=ET)
        label = target.strftime("%H:%M")
        if label not in completed and target <= now <= target+GRACE:
            prior = next((r for r in reversed(slots) if r["status"]=="RECORDED"),{})
            report = capture(read(public/"outcome_predictions.json"),read(public/"model_predictions.json"),
                             read(public/"sports.json"),now,target,prior)
            # Retry on the next backend refresh if essential data is unavailable.
            if report["status"]=="RECORDED":
                completed[label] = report
        if label not in completed and now > target + GRACE:
            completed[label] = {"slot":label,"scheduled_utc":target.astimezone(timezone.utc).isoformat(),
                                "status":"MISSED","missed_observed_utc":now.isoformat(),"games":[]}
        slots.append(completed.get(label,{"slot":label,"scheduled_utc":target.astimezone(timezone.utc).isoformat(),
                    "status":"PENDING" if now<target else "AWAITING_SOURCE",
                    "games":[]}))
    # Always persist slot state, including a completely missed day.
    save(archive,{"date":day.isoformat(),"timezone":"America/New_York","mode":"TRACK_ONLY","reports":slots})
    payload = {"date":day.isoformat(),"generated_utc":now.isoformat(),"timezone":"America/New_York","mode":"TRACK_ONLY",
               "scope":"DAILY_PREDICTION_RESEARCH","calibrated":False,"reports":slots}
    save(public/"daily_reports.json",payload)
    return payload


if __name__ == "__main__":
    payload=publish()
    print("DAILY_REPORT",payload["date"],[(r["slot"],r["status"],len(r["games"])) for r in payload["reports"]])
