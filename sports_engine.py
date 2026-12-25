
import json
from totals_engine import espn_totals, espn_moneylines
import requests
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

SPORTS = {
    "NBA": "basketball/nba",
    "NFL": "football/nfl",
    "NCAAB": "basketball/mens-college-basketball",
    "NCAAF": "football/college-football",
    "NHL": "hockey/nhl"
}

BASE = "https://site.api.espn.com/apis/site/v2/sports"
SESSION = requests.Session()
CACHE = {}
SCHEDULES = {}

def fetch(url, **params):
    response = SESSION.get(
        url, params=params, timeout=30
    )
    response.raise_for_status()
    return response.json()

def average(values):
    return round(mean(values), 2) if values else None

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def team_stats(path, team_id, cutoff):
    key = (path, team_id, cutoff)

    if key in CACHE:
        return CACHE[key]

    result = {
        "status": "UNAVAILABLE",
        "games_played": 0,
        "points_for": None,
        "points_against": None,
        "last_5": None,
        "last_10": None,
        "home_average": None,
        "away_average": None,
        "streak": None,
        "rest_days": None,
        "back_to_back": None,
        "form": None,
        "venue_splits": None,
        "win_pct": None,
        "average_margin": None
    }

    try:
        data = fetch(
            f"{BASE}/{path}/teams/{team_id}/schedule"
        )

        games = []

        for event in data.get("events", []):
            if event.get("date", "") >= cutoff:
                continue

            comp = event["competitions"][0]

            if not comp.get("status", {}).get(
                "type", {}
            ).get("completed"):
                continue

            teams = comp.get("competitors", [])

            own = next(
                (t for t in teams if
                 str(t["team"]["id"]) == str(team_id)),
                None
            )

            if own is None:
                continue

            opp = next(
                (t for t in teams if t is not own),
                None
            )

            if opp is None:
                continue

            def score(team):
                value = team.get("score")
                if isinstance(value, dict):
                    value = value.get("value")
                return number(value)

            a, b = score(own), score(opp)

            if a is None or b is None:
                continue

            sport_name=next((k for k,v in SPORTS.items() if v==path),None)
            if sport_name in ("NBA","NFL","NHL") and event.get("id"):
                eid=str(event["id"])
                sides={t.get("homeAway"):{"id":str(t["team"]["id"])} for t in teams}
                if "home" in sides and "away" in sides:
                    SCHEDULES.setdefault((sport_name,str(team_id)),{})[eid]=dict(sport=sport_name,id=eid,start=event["date"],teams=sides)
            games.append({
                "date": event["date"],
                "pf": a,
                "pa": b,
                "venue": "neutral" if comp.get("neutralSite") else own.get("homeAway"),
                "result": "W" if a > b else
                          "L" if a < b else "T"
            })

        games.sort(
            key=lambda g: g["date"], reverse=True
        )

        if games:
            streak = 0
            outcome = games[0]["result"]

            for game in games:
                if game["result"] != outcome:
                    break
                streak += 1

            days = (
                datetime.fromisoformat(
                    cutoff.replace("Z", "+00:00")
                ).astimezone(ZoneInfo("America/New_York")).date()
                -
                datetime.fromisoformat(
                    games[0]["date"].replace(
                        "Z", "+00:00"
                    )
                ).astimezone(ZoneInfo("America/New_York")).date()
            ).days

            def summarize(sample):
                return {
                    "games": len(sample),
                    "wins": sum(g["result"] == "W" for g in sample),
                    "losses": sum(g["result"] == "L" for g in sample),
                    "ties": sum(g["result"] == "T" for g in sample),
                    "win_pct": average([int(g["result"] == "W") for g in sample]),
                    "points_for": average([g["pf"] for g in sample]),
                    "points_against": average([g["pa"] for g in sample]),
                    "margin": average([g["pf"] - g["pa"] for g in sample]),
                    "total": average([g["pf"] + g["pa"] for g in sample])
                }

            result.update({
                "form": {"last_5": summarize(games[:5]), "last_10": summarize(games[:10])},
                "venue_splits": {v: summarize([g for g in games if g["venue"] == v]) for v in ("home", "away", "neutral")},
                "win_pct": summarize(games)["win_pct"],
                "average_margin": summarize(games)["margin"],
                "status": "CONNECTED",
                "games_played": len(games),
                "points_for": average(
                    [g["pf"] for g in games]
                ),
                "points_against": average(
                    [g["pa"] for g in games]
                ),
                "last_5": [
                    g["result"] for g in games[:5]
                ],
                "last_10": [
                    g["result"] for g in games[:10]
                ],
                "home_average": average([
                    g["pf"] for g in games
                    if g["venue"] == "home"
                ]),
                "away_average": average([
                    g["pf"] for g in games
                    if g["venue"] == "away"
                ]),
                "streak": f"{outcome}{streak}",
                "rest_days": max(0, days - 1),
                "back_to_back": days == 1
            })

    except Exception as error:
        result["error"] = str(error)

    CACHE[key] = result
    return result

def event_details(path, event_id, sport=None):
    try:
        data = fetch(f"{BASE}/{path}/summary", event=event_id)
        comps=data.get("header",{}).get("competitions",[])
        status=comps[0].get("status",{}) if comps else {}
        collected=datetime.now(timezone.utc).isoformat()
        comp = comps[0] if comps else {}
        header = data.get("header",{})
        identity = {"id":header.get("id"),"start":comp.get("date")}
        if str(comp.get("id")) == str(header.get("id")):
            identity.update({c.get("homeAway"):c.get("team",{}).get("id") for c in comp.get("competitors",[])})
        from pregame_context import summary_context
        from player_history import final_identity
        return {
            "status": "CONNECTED",
            "collected_utc": collected,
            "pregame_context": summary_context(sport,event_id,data,collected) if sport else None,
            "final_boxscore_identity": final_identity(sport,event_id,data,collected) if sport else None,
            "summary_identity": identity,
            "game_clock": {"state":status.get("type",{}).get("state"),"period":status.get("period"),"clock":status.get("displayClock")},
            "injuries": data.get("injuries"),
            "player_statistics": data.get("boxscore", {}).get("players"),
            "team_statistics": data.get("boxscore", {}).get("teams"),
            "leaders": data.get("leaders"),
            "predictor": data.get("predictor")
        }
    except Exception as exc:
        return {"status": "UNAVAILABLE", "error": str(exc)}

def collect(sport, path):
    params = {"limit": 500}

    if sport == "NCAAB":
        params["groups"] = 50
    elif sport == "NCAAF":
        params["groups"] = 80

    data = fetch(
        f"{BASE}/{path}/scoreboard", **params
    )

    games = []
    scoreboard_stamp=datetime.now(timezone.utc).isoformat()
    from pregame_context import scoreboard_context

    for event in data.get("events", []):
        comp = event["competitions"][0]
        odds = comp.get("odds", [])
        teams = {}

        for competitor in comp["competitors"]:
            team = competitor["team"]

            teams[competitor["homeAway"]] = {
                "id": team["id"],
                "abbreviation": team.get("abbreviation"),
                "name": team["displayName"],
                "score": competitor.get("score"),
                "record": competitor.get("records", []),
                "statistics": team_stats(
                    path, team["id"], event["date"]
                )
            }

        games.append({
            "id": event["id"],
            "sport": sport,
            "matchup": event["name"],
            "start": event["date"],
            "status": event["status"]["type"]["description"],
            "teams": teams,
            "total_markets": espn_totals(sport, odds, scoreboard_stamp),
            "moneyline_quotes": espn_moneylines(odds, scoreboard_stamp, home_id=teams["home"]["id"], away_id=teams["away"]["id"]) if (event.get("status") or {}).get("type",{}).get("state")=="pre" and scoreboard_context(sport,event,scoreboard_stamp) else [],
            "neutral_site": comp.get("neutralSite"),
            "conference_game": comp.get("conferenceCompetition"),
            "venue": comp.get("venue", {}).get("fullName"),
            "rest_differential": (teams["home"]["statistics"]["rest_days"] - teams["away"]["statistics"]["rest_days"]) if all(teams.get(v, {}).get("statistics", {}).get("rest_days") is not None for v in ("home", "away")) else None,
            "event_details": event_details(path, event["id"], sport),
            "scoreboard_context": scoreboard_context(sport,event,scoreboard_stamp),
            "player_props": [],
            "player_props_status": "PROVIDER_REQUIRED",
            "model_probability": None,
            "expected_value": None,
            "mode": "TRACK_ONLY"
        })

    return games

def run():
    output = {
        "project": "OmniQuant",
        "version": "2.2",
        "mode": "TRACK_ONLY",
        "updated_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "feeds": {},
        "games": []
    }

    for sport, path in SPORTS.items():
        try:
            games = collect(sport, path)
            output["games"].extend(games)
            output["feeds"][sport] = {
                "status": "CONNECTED",
                "games": len(games)
            }
        except Exception as error:
            output["feeds"][sport] = {
                "status": "ERROR",
                "error": str(error)
            }

    from player_results import backfill, ledger
    path=Path("backend_state/player_history.sqlite3")
    path.parent.mkdir(exist_ok=True)
    previous=Path("public/sports.json")
    old=json.loads(previous.read_text()) if previous.exists() else {}
    prior=old.get("player_results",[])
    output["player_results"]=[dict(r) for r in prior]
    def summary(sport,eid):
        r=SESSION.get(f"{BASE}/{SPORTS[sport]}/summary",params={"event":eid},timeout=(3,5))
        r.raise_for_status()
        return r.json()
    try:
        from player_history import run as run_player_history
        recovered=backfill(output,SCHEDULES,path,summary)
        report=run_player_history(output,Path("backend_state/player_history.sqlite3"),datetime.now(timezone.utc))
        report.update(additional_requests=recovered["attempts"],backfilled_events=recovered["added"])
        print("PLAYER_HISTORY_RESEARCH",json.dumps(report,allow_nan=False))
    except Exception as exc:
        output["player_history_health"]={"status":"UNAVAILABLE","error_type":type(exc).__name__,"additional_requests":0}
        print("PLAYER_HISTORY_RESEARCH_FAILED",type(exc).__name__)

    from free_sources import check as check_free_sources
    output["free_source_health"]=check_free_sources(output,SESSION,datetime.now(timezone.utc))
    from player_props import enrich
    enrich(output, final_verification=True)
    from player_results import restore_offers
    restore_offers(output,old,datetime.now(timezone.utc))
    try:
        output["player_results"]=ledger(output,prior,path,datetime.now(timezone.utc))
    except Exception as exc:
        output["player_results"]=prior
        output["player_props_health"]["ledger_error"]=type(exc).__name__
    for game in output["games"]:game.pop("_candidates",None)
    from prop_movements import enrich_movements
    Path('backend_state').mkdir(exist_ok=True)
    enrich_movements(output, 'backend_state/prop_quotes.sqlite3')
    from live_pace import enrich_live_player_pace
    enrich_live_player_pace(output, 'backend_state/prop_quotes.sqlite3')
    from prop_pipeline import enrich_nba
    enrich_nba(output)

    Path("data").mkdir(exist_ok=True)

    Path("data/sports.json").write_text(
        json.dumps(output, indent=2)
    )

    Path("public").mkdir(exist_ok=True)
    Path("public/sports.json").write_text(json.dumps(output, indent=2))
    print(json.dumps(output["feeds"], indent=2))

    if not any(
        f["status"] == "CONNECTED"
        for f in output["feeds"].values()
    ):
        raise RuntimeError("All sports feeds failed")

if __name__ == "__main__":
    run()
