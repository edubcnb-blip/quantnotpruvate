"""Bounded ESPN team-schedule recovery for upcoming teams lacking final history."""
from collections import Counter
from datetime import timedelta
from totals_engine import timestamp, number, final_segments, MIN_GAMES

SPORT_PATHS = {"NCAAF": "football/college-football", "NCAAB": "basketball/mens-college-basketball",
               "NBA": "basketball/nba", "NFL": "football/nfl", "NHL": "hockey/nhl"}
PRIORITY = {sport: i for i, sport in enumerate(SPORT_PATHS)}
MAX_TEAM_REQUESTS = 8


def final_from_schedule(sport, event, team_id, cutoff, rejected=None):
    """Use only completed, embargo-eligible two-team finals with explicit IDs."""
    def reject(reason):
        if rejected is not None:
            rejected[reason] += 1
        return None
    try:
        start = timestamp(event["date"])
        eid = str(event.get("id") or "")
        if start is None or not eid:
            return reject("MISSING_EVENT_OR_DATE")
        if start > cutoff:
            return reject("EMBARGO_OR_FUTURE")
        comp = event["competitions"][0]
        if comp.get("status", {}).get("type", {}).get("completed") is not True:
            return reject("NOT_COMPLETED")
        teams = comp["competitors"]
        if len(teams) != 2:
            return reject("PARTICIPANT_COUNT")
        sides = {t["homeAway"]: t for t in teams}
        home, away = sides["home"], sides["away"]
        hid, aid = str(home["team"].get("id") or ""), str(away["team"].get("id") or "")
        if not hid or not aid or hid == aid or str(team_id) not in (hid, aid):
            return reject("TEAM_ID_MISMATCH")
        def score(t):
            value = t.get("score")
            if isinstance(value, dict):
                value = value.get("value")
            return number(value)
        h, a = score(home), score(away)
        if h is None or a is None:
            return reject("MISSING_FINAL_SCORE")
        return dict(sport=sport, event_id=eid, date=start, home_id=hid, away_id=aid,
                    home=home["team"].get("displayName"), away=away["team"].get("displayName"),
                    home_score=h, away_score=a, history_source="ESPN team schedule",
                    **final_segments(sport, dict(home, score=h), dict(away, score=a)))
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        return reject("UNRECOGNIZED_EVENT_SHAPE")


def recover_history(upcoming, history, now, fetch_schedule, *, max_requests=MAX_TEAM_REQUESTS):
    cutoff = now - timedelta(hours=24)
    counts = Counter()
    known = set()
    for r in history:
        sport, eid = r.get("sport"), str(r.get("event_id"))
        key = (sport, eid)
        if key in known:
            continue
        known.add(key)
        date = timestamp(r.get("date"))
        if date is None or date > cutoff or any(number(r.get(k)) is None for k in ("home_score", "away_score")):
            continue
        for side in ("home_id", "away_id"):
            counts[sport, str(r.get(side))] += 1
    needed = set()
    for g in upcoming:
        sport = g.get("sport")
        if sport not in SPORT_PATHS:
            continue
        for side in ("home_id", "away_id"):
            team = str(g.get(side) or "")
            if team and counts[sport, team] < MIN_GAMES:
                needed.add((sport, team))
    requests = 0
    added, diagnostics = [], []
    for sport, team in sorted(needed, key=lambda x: (PRIORITY[x[0]], counts[x], x[1])):
        if counts[sport, team] >= MIN_GAMES:
            continue
        if requests >= max_requests:
            break
        requests += 1
        before = counts[sport, team]
        recovered = 0
        seen = 0
        rejected = Counter()
        try:
            data = fetch_schedule(SPORT_PATHS[sport], team)
            for event in data.get("events", []):
                seen += 1
                row = final_from_schedule(sport, event, team, cutoff, rejected)
                if row is None:
                    continue
                key = sport, row["event_id"]
                if key in known:
                    rejected["ALREADY_PRESENT"] += 1
                    continue
                known.add(key)
                added.append(row)
                recovered += 1
                for side in ("home_id", "away_id"):
                    counts[sport, row[side]] += 1
            status = "OK" if seen else "EMPTY_SCHEDULE"
        except Exception as exc:
            status = type(exc).__name__
        diagnostics.append(dict(sport=sport, team_id=team, before=before,
                                after=counts[sport, team], added=recovered, events_seen=seen,
                                rejected=dict(rejected), status=status))
    return added, {"requests": requests, "added": len(added), "teams_initially_missing": len(needed),
                   "teams_still_missing": sum(counts[k] < MIN_GAMES for k in needed),
                   "attempts": diagnostics}
