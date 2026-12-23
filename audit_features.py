"""Versioned schedule-aware feature candidate, separate from active predictions.

Scores remain embargoed. Schedule starts are used without their outcomes.
Historical final starts are a schedule proxy, not timestamped historical
schedule snapshots, so this retrospective candidate cannot certify promotion.
"""
from bisect import bisect_left
from collections import defaultdict
import pandas as pd
from outcome_engine import utc
from shadow_research import EMBARGO, add_result, team_features

VERSION = "shadow_schedule_candidate_v1"


def schedule_index(past, upcoming=(), as_of=None):
    starts = defaultdict(set)
    for r in past:
        start = utc(r["date"])
        if pd.isna(start) or (as_of is not None and start > as_of):
            continue
        for side in ("home_id","away_id"):
            starts[str(r[side])].add(start)
    for r in upcoming:
        start = utc(r.get("date",r.get("start",r.get("start_utc"))))
        observed = utc(r.get("schedule_observed_utc",(r.get("scoreboard_context") or {}).get("observed_utc")))
        # A live future schedule must have a valid observation no later than as_of.
        if pd.isna(start) or as_of is None or pd.isna(observed) or observed > as_of:
            continue
        for side in ("home_id","away_id"):
            starts[str(r[side])].add(start)
    return {team:sorted(ts) for team,ts in starts.items()}


def schedule_counts(starts, at):
    i = bisect_left(starts,at)
    j = bisect_left(starts,at-pd.Timedelta(days=14))
    rest = min(336.,(at-starts[i-1]).total_seconds()/3600) if i else 336.
    return i-j,rest


def features(teams, game, start, schedules, use_schedule=True):
    values = []
    for side in ("home","away"):
        team = str(game[side+"_id"])
        f = team_features(teams.get(team,[]), start, side)
        if f is None:
            return None
        if use_schedule:
            f[8],f[10] = schedule_counts(schedules.get(team,[]),start)
        values.append(f)
    h,a = values
    return h+a+[x-y for x,y in zip(h,a)]


def training_examples(rows, now, lead_hours=1, use_schedule=True):
    """One-hour forecast cutoff (fixed for the candidate), start-anchored features."""
    teams = defaultdict(list)
    x,y,dates,ids = [],[],[],[]
    eligible = sorted((r for r in rows if r["date"] <= now-EMBARGO), key=lambda r:r["date"])
    schedules = schedule_index(eligible)
    cursor = 0
    for game in eligible:
        start = game["date"]
        cutoff = start-pd.Timedelta(hours=lead_hours)-EMBARGO
        while cursor < len(eligible) and eligible[cursor]["date"] <= cutoff:
            add_result(teams,eligible[cursor])
            cursor += 1
        f = features(teams,game,start,schedules,use_schedule)
        if f is not None and game["home_score"] != game["away_score"]:
            x.append(f)
            y.append(int(game["home_score"]>game["away_score"]))
            dates.append(start)
            ids.append(str(game["event_id"]))
    return x,y,dates,ids


def live_features(history, upcoming, game, as_of):
    """Candidate inference only. Start anchors windows; as_of anchors outcomes."""
    as_of = utc(as_of)
    start = utc(game.get("date",game.get("start",game.get("start_utc"))))
    if pd.isna(start) or start <= as_of:
        return None
    sport = game["sport"]
    past = sorted((r for r in history if r["sport"] == sport and utc(r["date"]) <= as_of),
                  key=lambda r:utc(r["date"]))
    teams = defaultdict(list)
    for r in past:
        if utc(r["date"]) <= as_of-EMBARGO:
            add_result(teams,dict(r,date=utc(r["date"])))
    schedule = schedule_index(past,[r for r in upcoming if r["sport"]==sport],as_of)
    return features(teams,game,start,schedule)

