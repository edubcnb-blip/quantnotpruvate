"""Bounded, resumable historical archive for isolated research, not live picks.

Historical ESPN finals can reconstruct scores, starts, season and venue; they
cannot establish when schedules or injuries were originally known.
"""
import argparse
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import math
import re
import pandas as pd

SPORT_PATHS = {"NBA":"basketball/nba", "NCAAB":"basketball/mens-college-basketball",
               "NFL":"football/nfl","NCAAF":"football/college-football","NHL":"hockey/nhl"}
VERSION = "audit_history_v1"


def parse_final(sport, event, observed):
    try:
        comp = event["competitions"][0]
        if event["status"]["type"].get("completed") is not True:
            return None
        sides = {x["homeAway"]:x for x in comp["competitors"]}
        h,a = sides["home"],sides["away"]
        start = pd.to_datetime(event["date"],utc=True)
        hs,aw = float(h["score"]),float(a["score"])
        hid,aid = str(h["team"]["id"]),str(a["team"]["id"])
        eid = str(event["id"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+",eid) or not all(math.isfinite(x) and x>=0 for x in (hs,aw)) or hid==aid or pd.isna(start) or start>=observed:
            return None
        neutral = comp.get("neutralSite")
        season = (event.get("season") or {}).get("year")
        return dict(sport=sport,event_id=eid,date=start.isoformat(),home_id=hid,away_id=aid,
                    home_score=hs,away_score=aw,season=str(season) if season else None,
                    neutral_site=neutral if isinstance(neutral,bool) else None,
                    observed_utc=observed.isoformat(),source="ESPN_RETROSPECTIVE_FINAL")
    except (KeyError,ValueError,TypeError,IndexError,OverflowError):
        return None


def archive(directory, fetch, now, max_requests=10, years=3):
    """fetch(sport, day) must return an ESPN dated scoreboard JSON object."""
    if not 0 <= max_requests <= 30 or not 1 <= years <= 5:
        raise ValueError("Invalid bounded archive configuration")
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    state_path=directory/"cursor.json"
    state=json.loads(state_path.read_text()) if state_path.exists() else {}
    days_open={s:pd.Timestamp(state.get(s,(now.floor("D")-pd.Timedelta(days=1)).isoformat())) for s in SPORT_PATHS}
    oldest=now.floor("D")-pd.DateOffset(years=years)
    failures=set(); calls=0; added=0; health={}
    def save_cursor():
        tmp=state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({s:v.isoformat() for s,v in days_open.items()}))
        tmp.replace(state_path)
    while calls<max_requests:
        active=[s for s in SPORT_PATHS if s not in failures and days_open[s]>=oldest]
        if not active: break
        # Most recent outstanding day first; rotate across sports.
        s=max(active,key=lambda k:days_open[k]); day=days_open[s]
        dest=directory/s/(day.strftime("%Y%m%d")+".json")
        dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists():
            days_open[s]-=pd.Timedelta(days=1); save_cursor(); continue
        calls+=1
        try:
            payload=fetch(s,day)
            if not isinstance(payload.get("events"),list) or len(payload["events"])>=1000:
                raise ValueError("Invalid/truncated scoreboard")
            final_events=[e for e in payload["events"] if e.get("status",{}).get("type",{}).get("completed") is True]
            rows=[r for e in final_events if (r:=parse_final(s,e,now)) is not None]
            if len(rows)!=len(final_events): raise ValueError("Malformed final record; retry date")
            # Do not mark a date complete when scheduled/in-progress events are present.
            if any(e.get("status",{}).get("type",{}).get("completed") is not True and
                   e.get("status",{}).get("type",{}).get("name") not in ("STATUS_CANCELED","STATUS_POSTPONED")
                   for e in payload["events"]):
                raise ValueError("Unfinalized events; retry later")
            tmp=dest.with_suffix(".tmp"); tmp.write_text(json.dumps(rows,allow_nan=False)); tmp.replace(dest)
            added+=len(rows); days_open[s]-=pd.Timedelta(days=1); save_cursor(); health[s]="OK"
        except Exception as exc:
            failures.add(s); health[s]=type(exc).__name__
            if getattr(getattr(exc,"response",None),"status_code",None) in (401,403,429):
                break
    return dict(version=VERSION,requests=calls,finals_added=added,health=health,
                next_date={s:v.isoformat() for s,v in days_open.items()})


def merged_history(history_path, archive_dir):
    """Keep confirmed existing outcomes; metadata only when identity/start agree."""
    base=pd.read_csv(history_path,dtype={"event_id":str,"home_id":str,"away_id":str}).to_dict("records")
    records={(str(r["sport"]),str(r["event_id"])):r for r in base}
    conflicts=0
    for file in sorted(Path(archive_dir).glob("*/*.json")):
        for r in json.loads(file.read_text()):
            k=r["sport"],r["event_id"]
            if k not in records:
                records[k]=r; continue
            old=records[k]
            if (str(old["home_id"]),str(old["away_id"]),float(old["home_score"]),float(old["away_score"])) != (
                r["home_id"],r["away_id"],r["home_score"],r["away_score"]) or pd.to_datetime(old["date"],utc=True)!=pd.to_datetime(r["date"],utc=True):
                conflicts+=1; continue
            for field in ("season","neutral_site","source","observed_utc"):
                if pd.isna(old.get(field)) and r.get(field) is not None: old[field]=r[field]
    return list(records.values()),conflicts


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--directory",default="audit_archive")
    p.add_argument("--max-requests",type=int,default=10)
    p.add_argument("--boxscore-limit",type=int,default=5)
    a=p.parse_args()
    if not 0 <= datetime.now(ZoneInfo("America/New_York")).hour < 4:
        raise SystemExit("Archive provider calls restricted to midnight–4 a.m. Eastern")
    import requests
    session=requests.Session()
    def fetch(s,day):
        params={"dates":day.strftime("%Y%m%d"),"limit":1000}
        if s=="NCAAB": params["groups"]=50
        if s=="NCAAF": params["groups"]=80
        response=session.get("https://site.api.espn.com/apis/site/v2/sports/"+SPORT_PATHS[s]+"/scoreboard",
                             params=params,timeout=(3,6)); response.raise_for_status()
        return response.json()
    now=pd.Timestamp.now(tz="UTC")
    result=archive(a.directory,fetch,now,a.max_requests)
    print("AUDIT_HISTORY",json.dumps(result))
    if not any(v in ("HTTPError",) for v in result["health"].values()):
        from audit_boxscores import backfill
        def fetch_box(s,eid):
            response=session.get("https://site.api.espn.com/apis/site/v2/sports/"+SPORT_PATHS[s]+"/summary",
                                 params={"event":eid},timeout=(3,6))
            response.raise_for_status()
            return response.json()
        print("AUDIT_BOXSCORES",json.dumps(backfill(a.directory,fetch_box,now,a.boxscore_limit)))


if __name__=="__main__": main()
