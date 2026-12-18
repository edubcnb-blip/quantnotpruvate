"""Fetch offered player markets; never invent odds or model probabilities."""
import math
import unicodedata
import os
from collections import Counter
from datetime import datetime, timezone
from verification_policy import ET

import requests

SPORT_KEYS = {
    "NBA": ("basketball_nba", "player_points,player_rebounds,player_assists,player_threes,player_points_rebounds_assists"),
    "NFL": ("americanfootball_nfl", "player_pass_yds,player_rush_yds,player_reception_yds,player_anytime_td,player_receptions"),
    "NHL": ("icehockey_nhl", "player_goals,player_assists,player_shots_on_goal,player_total_saves,player_points"),
}
BASE = "https://api.the-odds-api.com/v4/sports"
STOP_STATUSES = {"ODDS_HTTP_401", "ODDS_HTTP_429"}

class ProviderError(Exception):
    """Use a redacted status only; never propagate a URL containing an API key."""


def status_for(exc):
    return str(exc) if isinstance(exc, ProviderError) else "PROVIDER_UNAVAILABLE"


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a time zone")
    return parsed


def norm(value):
    name = "".join(c for c in unicodedata.normalize("NFKD",value).casefold() if c.isalnum())
    return {"laclippers":"losangelesclippers", "lalakers":"losangeleslakers",
            "utahhockeyclub":"utahmammoth"}.get(name, name)


def matching_events(game, events, start):
    """Require matching teams and time, never use an ambiguous match."""
    matches = []
    for event in events:
        try:
            if (event.get("id") and
                all(norm(event[side + "_team"]) == norm(game["teams"][side]["name"])
                    for side in ("home", "away")) and
                abs((timestamp(event["commence_time"]) - start).total_seconds()) < 7200):
                matches.append(event)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return matches


def offered_rows(data):
    if not isinstance(data, dict) or not isinstance(data.get("bookmakers"), list):
        raise ValueError("Invalid bookmaker response")
    rows = []
    for book in data["bookmakers"]:
        for market in book.get("markets", []):
            for offer in market.get("outcomes", []):
                if not all((offer.get("description"), market.get("key"), book.get("key"), offer.get("name"))):
                    continue
                price = offer.get("price")
                if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price <= 1:
                    continue
                rows.append({"player": offer["description"], "market": market["key"],
                             "bookmaker": book["key"], "side": offer["name"],
                             "line": offer.get("point"), "decimal_odds": price,
                             "updated_utc": market.get("last_update", book.get("last_update")),
                             "projection": None, "model_probability": None,
                             "expected_value": None, "mode": "TRACK_ONLY"})
    return rows


def enrich(output, *, session=None, now=None, final_verification=False):
    key = (os.getenv("ODDS_API_KEY") or "").strip()
    now = now or datetime.now(timezone.utc)
    games = output["games"]
    eligible = {}
    attempts = 0
    blocked = None
    auth = "NOT_CONFIGURED" if not key else "UNVERIFIED"
    for game in games:
        game["player_props"] = []
        try:
            if game.get("sport") not in SPORT_KEYS:
                game["player_props_status"] = "UNSUPPORTED_SPORT"
                continue
            start = timestamp(game["start"])
            if start <= now:
                game["player_props_status"] = "PREGAME_ONLY"
            elif final_verification and start.astimezone(ET).date()!=now.astimezone(ET).date():
                game["player_props_status"] = "AWAITING_GAME_DAY_VERIFICATION"
            elif not key:
                game["player_props_status"] = "API_KEY_REQUIRED"
            else:
                game["player_props_status"] = "PENDING"
                eligible.setdefault(game["sport"], []).append((game, start))
        except (KeyError, TypeError, ValueError, AttributeError):
            game["player_props_status"] = "INVALID_EVENT"

    def get(path, **params):
        nonlocal attempts, auth
        attempts += 1
        response = session.get(BASE + path, params=params, headers={"x-api-key": key}, timeout=15)
        if not response.ok:
            if response.status_code == 460:
                raise ProviderError("VERIFICATION_WINDOW_CLOSED" if response.json().get("status")=="VERIFICATION_WINDOW_CLOSED" else "QUOTA_GUARD")
            if response.status_code == 401:
                auth = "REJECTED"
            raise ProviderError("ODDS_HTTP_" + str(response.status_code))
        payload = response.json()
        auth = "ACCEPTED"
        return payload

    quota_health = {}
    owned_session = session is None and bool(eligible)
    if owned_session:
        from odds_quota import QuotaSession
        session = QuotaSession(requests.Session(), "props", now=now, final_verification=final_verification)
    try:
        sport_order = list(SPORT_KEYS.items())
        if owned_session:
            offset = now.date().toordinal() % len(sport_order)
            sport_order = sport_order[offset:] + sport_order[:offset]
        matched = {}
        for sport, (provider, markets) in sport_order:
            scheduled = eligible.get(sport, [])
            if not scheduled:
                continue
            if blocked:
                for game, _ in scheduled:
                    game["player_props_status"] = blocked
                continue
            try:
                events = get(f"/{provider}/events")
                if not isinstance(events, list):
                    raise ValueError("Invalid events response")
            except (requests.RequestException, ProviderError, ValueError, TypeError) as exc:
                status = status_for(exc)
                if status in STOP_STATUSES:
                    blocked = status
                for game, _ in scheduled:
                    game["player_props_status"] = status
                continue
            for game, start in sorted(scheduled, key=lambda pair: pair[1]):
                if blocked:
                    game["player_props_status"] = blocked
                    continue
                try:
                    matches = matching_events(game, events, start)
                    if len(matches) != 1:
                        game["player_props_status"] = "AMBIGUOUS_MATCH" if matches else "NO_MATCH"
                        continue
                    if owned_session:
                        matched.setdefault(sport, []).append((game, provider, matches[0]["id"], markets))
                        continue
                    data = get(f"/{provider}/events/{matches[0]['id']}/odds",
                               regions="us", markets=markets, oddsFormat="decimal")
                    rows = offered_rows(data)
                    game["player_props"] = rows
                    game["player_props_status"] = "CONNECTED" if rows else "NO_MARKETS"
                except (requests.RequestException, ProviderError, ValueError, KeyError, TypeError, AttributeError) as exc:
                    status = status_for(exc)
                    game["player_props_status"] = status
                    if status in STOP_STATUSES:
                        blocked = status
        if owned_session:
            # Reuse full bundles already paid for, then distribute one market per
            # event round-robin across leagues before buying any extra markets.
            # All requested markets remain supported; six daily credits cannot
            # buy every market for every game.
            pending = []
            for index in range(max((len(v) for v in matched.values()), default=0)):
                for sport, _ in sport_order:
                    items = matched.get(sport, [])
                    if index < len(items):
                        pending.append(items[index])
            def pull(game, provider, event_id, markets):
                nonlocal blocked
                path = f"/{provider}/events/{event_id}/odds"
                try:
                    data = get(path, regions="us", markets=markets, oddsFormat="decimal")
                    rows = offered_rows(data)
                    game["player_props"].extend(rows)
                    game["player_props_status"] = "CONNECTED" if game["player_props"] else "NO_MARKETS"
                except (requests.RequestException, ProviderError, ValueError, KeyError, TypeError, AttributeError) as exc:
                    status = status_for(exc)
                    if not game["player_props"]:
                        game["player_props_status"] = status
                    if status in STOP_STATUSES:
                        blocked = status
            uncovered = []
            for game, provider, event_id, markets in pending:
                path = f"/{provider}/events/{event_id}/odds"
                cached = session.cached(BASE + path, {"regions":"us","markets":markets,"oddsFormat":"decimal"})
                if not cached and provider in ("americanfootball_nfl", "icehockey_nhl"):
                    cached = session.cached(BASE + path, {"regions":"us","markets":markets.rsplit(",",1)[0],"oddsFormat":"decimal"})
                if cached:
                    game["player_props"] = offered_rows(cached.json())
                    game["player_props_status"] = "CONNECTED" if game["player_props"] else "NO_MARKETS"
                else:
                    keys = markets.split(",")
                    if provider == "icehockey_nhl":
                        keys.remove("player_shots_on_goal")
                        keys.insert(0, "player_shots_on_goal")
                    uncovered.append((game, provider, event_id, keys))
            # Read all single-market cache entries before allocating new credits.
            # A paid response can outlive the provider event catalog.
            for game,provider,event_id,keys in uncovered:
                for market in keys[:]:
                    prior=session.cached(BASE+f"/{provider}/events/{event_id}/odds",{"regions":"us","markets":market,"oddsFormat":"decimal"})
                    if prior:
                        keys.remove(market)
                        game["player_props"].extend(offered_rows(prior.json()))
                        game["player_props_status"]="CONNECTED" if game["player_props"] else "NO_MARKETS"
            uncovered.sort(key=lambda item:bool(item[0]["player_props"]))
            for index in range(max((len(v[3]) for v in uncovered), default=0)):
                for game, provider, event_id, markets in uncovered:
                    if index >= len(markets):
                        continue
                    if blocked:
                        if not game["player_props"]:
                            game["player_props_status"] = blocked
                        continue
                    pull(game, provider, event_id, markets[index])
            quota_health = session.health()
        else:
            quota_health = {}
    finally:
        if owned_session:
            session.close()
    output["player_props_health"] = {
        "provider": "The Odds API",
        "authentication": auth,
        "checked_utc": now.isoformat(),
        "request_attempts": attempts,
        "stopped_reason": blocked,
        "game_status_counts": dict(Counter(g["player_props_status"] for g in games)),
        "offers_count": sum(len(g["player_props"]) for g in games),
        **quota_health,
    }
