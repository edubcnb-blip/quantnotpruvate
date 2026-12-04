
import json
import requests
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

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
        "back_to_back": None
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

            games.append({
                "date": event["date"],
                "pf": a,
                "pa": b,
                "venue": own.get("homeAway"),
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
                ).date()
                -
                datetime.fromisoformat(
                    games[0]["date"].replace(
                        "Z", "+00:00"
                    )
                ).date()
            ).days

            result.update({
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

    for event in data.get("events", []):
        comp = event["competitions"][0]
        odds = comp.get("odds", [])
        teams = {}

        for competitor in comp["competitors"]:
            team = competitor["team"]

            teams[competitor["homeAway"]] = {
                "id": team["id"],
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
            "sportsbook_odds": odds,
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
        "version": "2.0",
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

    Path("data").mkdir(exist_ok=True)

    Path("data/sports.json").write_text(
        json.dumps(output, indent=2)
    )

    print(json.dumps(output["feeds"], indent=2))

    if not any(
        f["status"] == "CONNECTED"
        for f in output["feeds"].values()
    ):
        raise RuntimeError("All sports feeds failed")

if __name__ == "__main__":
    run()
