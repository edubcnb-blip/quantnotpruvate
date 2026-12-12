"""Fetch offered player markets; never invent odds or model probabilities."""
import os
import requests
from datetime import datetime, timezone

SPORT_KEYS = {
    "NBA": ("basketball_nba", "player_points,player_rebounds,player_assists,player_threes,player_points_rebounds_assists"),
    "NFL": ("americanfootball_nfl", "player_pass_yds,player_rush_yds,player_reception_yds,player_anytime_td"),
    "NHL": ("icehockey_nhl", "player_goals,player_assists,player_shots_on_goal,player_total_saves"),
    "NCAAB": ("basketball_ncaab", "player_points,player_rebounds,player_assists"),
    "NCAAF": ("americanfootball_ncaaf", "player_pass_yds,player_rush_yds,player_reception_yds"),
}

def enrich(output):
    key = os.getenv("ODDS_API_KEY")
    if not key:
        for game in output["games"]:
            game["player_props_status"] = "API_KEY_REQUIRED"
        return
    session = requests.Session()
    base = "https://api.the-odds-api.com/v4/sports"
    def get(path, **params):
        response = session.get(base + path, params={"apiKey": key, **params}, timeout=15)
        if not response.ok:
            raise RuntimeError("ODDS_HTTP_" + str(response.status_code))
        return response.json()
    def norm(s):
        return "".join(c for c in s.casefold() if c.isalnum())
    for sport, (provider, markets) in SPORT_KEYS.items():
        games = [g for g in output["games"] if g["sport"] == sport]
        if not games:
            continue
        try:
            events = get(f"/{provider}/events")
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            for game in games:
                game["player_props_status"] = str(exc) if isinstance(exc, RuntimeError) and str(exc).startswith("ODDS_HTTP_") else "PROVIDER_UNAVAILABLE"
            continue
        for game in games:
            try:
                start = datetime.fromisoformat(game["start"].replace("Z", "+00:00"))
                if start <= datetime.now(timezone.utc):
                    game["player_props_status"] = "PREGAME_ONLY"
                    continue
                match = next((e for e in events if all(norm(e[v+"_team"]) == norm(game["teams"][v]["name"]) for v in ("home","away")) and abs((datetime.fromisoformat(e["commence_time"].replace("Z","+00:00"))-start).total_seconds()) < 7200), None)
                if not match:
                    game["player_props_status"] = "NO_MATCH"
                    continue
                data = get(f"/{provider}/events/{match['id']}/odds", regions="us", markets=markets, oddsFormat="decimal")
                rows = []
                for book in data.get("bookmakers", []):
                    for market in book.get("markets", []):
                        for offer in market.get("outcomes", []):
                            if not offer.get("description"):
                                continue
                            rows.append({"player": offer["description"], "market": market["key"], "bookmaker": book["key"], "side": offer["name"], "line": offer.get("point"), "decimal_odds": offer.get("price"), "updated_utc": market.get("last_update", book.get("last_update")), "projection": None, "model_probability": None, "expected_value": None, "mode": "TRACK_ONLY"})
                game["player_props"] = rows
                game["player_props_status"] = "CONNECTED" if rows else "NO_MARKETS"
            except (requests.RequestException, RuntimeError, ValueError, KeyError) as exc:
                game["player_props_status"] = str(exc) if isinstance(exc, RuntimeError) and str(exc).startswith("ODDS_HTTP_") else "PROVIDER_UNAVAILABLE"
