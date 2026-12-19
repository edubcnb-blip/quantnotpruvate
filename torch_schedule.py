"""Bounded schedule-only ESPN queries for prospective overnight research."""
import pandas as pd
import requests

SPORT_PATHS = {
    "NBA":"basketball/nba", "NFL":"football/nfl", "NHL":"hockey/nhl",
    "NCAAB":"basketball/mens-college-basketball", "NCAAF":"football/college-football",
}
BASE = "https://site.api.espn.com/apis/site/v2/sports"


def refresh(snapshot, now, session=None, clock=None):
    """Query only schedule data for three calendar days (at most 15 calls).
    Reuse the dashboard snapshot on partial source errors; an authoritative
    observed non-pregame event always supersedes a cached scheduled event.
    """
    now = pd.Timestamp(now)
    if now.tzinfo is None:
        raise ValueError("UTC-aware time required")
    now = now.tz_convert("UTC")
    session = session or requests.Session()
    clock = clock or (lambda: pd.Timestamp.now(tz="UTC"))
    original_stamp = pd.to_datetime(snapshot.get("updated_utc"),utc=True,errors="coerce")
    games = {}
    if not pd.isna(original_stamp) and original_stamp <= now and now-original_stamp <= pd.Timedelta(hours=12):
        for g in snapshot.get("games",[]):
            if g.get("sport") in SPORT_PATHS and g.get("id"):
                games[(g["sport"],str(g["id"]))] = dict(g, schedule_observed_utc=original_stamp.isoformat(),
                                                        schedule_source="DASHBOARD_CACHE")
    requests_count = 0
    coverage = {}
    days = pd.date_range(now.floor("D"), (now+pd.Timedelta(hours=48)).floor("D"), freq="D")
    for sport,path in SPORT_PATHS.items():
        coverage[sport] = dict(ok=0,errors=0,events=0)
        for day in days:
            params={"dates":day.strftime("%Y%m%d"),"limit":1000}
            if sport=="NCAAB":
                params["groups"]=50
            elif sport=="NCAAF":
                params["groups"]=80
            requests_count+=1
            try:
                r=session.get(f"{BASE}/{path}/scoreboard",params=params,timeout=(3,5))
                r.raise_for_status()
                events=r.json()["events"]
                if not isinstance(events,list):
                    raise ValueError("Missing schedule events")
                observed=pd.Timestamp(clock()).tz_convert("UTC")
                coverage[sport]["ok"]+=1
                for e in events:
                    try:
                        key=(sport,str(e["id"]))
                        status=e["status"]["type"]
                        # Only an explicit pregame status can be recorded. Do not
                        # leave an old scheduled copy after a status change.
                        if status.get("state")!="pre" or status.get("completed") is True:
                            games.pop(key,None)
                            continue
                        start=pd.to_datetime(e["date"],utc=True)
                        if start<=observed or start>now+pd.Timedelta(hours=48):
                            games.pop(key,None)
                            continue
                        sides={c["homeAway"]:{"id":str(c["team"]["id"])}
                               for c in e["competitions"][0]["competitors"]}
                        if not sides.get("home") or not sides.get("away"):
                            games.pop(key,None)
                            continue
                        games[key]=dict(sport=sport,id=key[1],start=start.isoformat(),
                                        status="Scheduled",teams=sides,
                                        schedule_observed_utc=observed.isoformat(),
                                        schedule_source="ESPN_DATED_SCOREBOARD")
                        coverage[sport]["events"]+=1
                    except (KeyError,IndexError,TypeError,ValueError):
                        continue
            except (requests.RequestException,KeyError,TypeError,ValueError):
                coverage[sport]["errors"]+=1
    stamp=pd.Timestamp(clock()).tz_convert("UTC")
    return dict(updated_utc=stamp.isoformat(),games=list(games.values()),
                schedule_health=coverage,schedule_requests=requests_count)


if __name__=="__main__":
    raise SystemExit("Use torch_prospective.py --refresh-schedule")
