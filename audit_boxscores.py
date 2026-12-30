"""Bounded free ESPN final-boxscore enrichment for research only.

No inference of injuries, EPA or xG. Only values explicitly present in
confirmed final game boxscores are parsed. Historical availability is a
retrospective proxy and is subject to the result embargo.
"""
import json
import math
import re
from pathlib import Path
import pandas as pd


def number(value):
    try:
        x=float(str(value).replace(",",""))
        return x if math.isfinite(x) and x>=0 else None
    except (ValueError,TypeError): return None


def attempts(value):
    try:
        first,last=str(value).split("-")
        made,attempted=number(first),number(last)
        return attempted if made is not None and attempted is not None and made<=attempted else None
    except ValueError: return None


def parse_boxscore(sport,event,summary):
    box=summary.get("boxscore",{}).get("teams",[])
    header=summary.get("header",{}); comp=(header.get("competitions") or [{}])[0]
    if str(header.get("id",comp.get("id")))!=str(event["event_id"]) or comp.get("status",{}).get("type",{}).get("completed") is not True:
        return {}
    ids={str(event["home_id"]),str(event["away_id"])}
    stats={str(team.get("team",{}).get("id")):{r.get("name"):r.get("displayValue") for r in team.get("statistics",[])}
           for team in box}
    if set(stats)!=ids: return {}
    output={}
    for team,s in stats.items():
        if sport in ("NBA","NCAAB"):
            fga=attempts(s.get("fieldGoalsMade-fieldGoalsAttempted"))
            fta=attempts(s.get("freeThrowsMade-freeThrowsAttempted"))
            orb=number(s.get("offensiveRebounds")); to=number(s.get("turnovers"))
            if None not in (fga,fta,orb,to):
                poss=fga+.44*fta-orb+to
                if poss>0: output[team]={"possessions":poss}
        elif sport=="NHL":
            shots=number(s.get("shotsOnGoal"))
            if shots is not None: output[team]={"shots_for":shots}
        else:
            yards_play=number(s.get("yardsPerPlay"))
            if yards_play is not None: output[team]={"yards_per_play":yards_play}
    if sport in ("NBA","NCAAB") and set(output)==ids:
        h,a=str(event["home_id"]),str(event["away_id"])
        pace=(output[h]["possessions"]+output[a]["possessions"])/2
        for team,pts,against in ((h,event["home_score"],event["away_score"]),(a,event["away_score"],event["home_score"])):
            output[team].update(possessions=pace,off_rating=100*pts/pace,def_rating=100*against/pace)
    if sport == "NBA":
        # Enrich the existing research archive using the same confirmed final response.
        # No extra provider calls or changes to non-NBA metrics.
        from audit_nba import nba_box_metrics
        points={str(event["home_id"]):event["home_score"],str(event["away_id"]):event["away_score"]}
        for team, metrics in nba_box_metrics(stats,points).items():
            output.setdefault(team,{}).update(metrics)
    if sport in ("NFL","NCAAF") and set(output)==ids:
        h,a=str(event["home_id"]),str(event["away_id"])
        output[h]["opp_yards_per_play"]=output[a]["yards_per_play"]
        output[a]["opp_yards_per_play"]=output[h]["yards_per_play"]
    return output


def backfill(directory, fetch, now, limit=5):
    root=Path(directory); completed=root/"boxscores"; completed.mkdir(exist_ok=True,parents=True)
    if not 0<=limit<=10: raise ValueError("Invalid boxscore request cap")
    # Round robin across sports, avoid indefinitely retrying final events with absent stats.
    seen={}
    for src in sorted(root.glob("*/*.json")):
        if src.parent.name=="boxscores": continue
        for r in json.loads(src.read_text()):
            seen[(r["sport"],r["event_id"])]=r
    by_sport={}
    for (s,e),r in seen.items():
        if re.fullmatch(r"[A-Za-z0-9_-]+",e) and not (completed/s/(e+".json")).exists(): by_sport.setdefault(s,[]).append(r)
    for rows in by_sport.values(): rows.sort(key=lambda r:r["date"],reverse=True)
    calls=0; added=0
    while calls<limit and any(by_sport.values()):
        for s,rows in by_sport.items():
            if not rows or calls>=limit: continue
            r=rows.pop(0); calls+=1
            try:
                m=parse_boxscore(s,r,fetch(s,r["event_id"]))
                dest=completed/s/(r["event_id"]+".json"); dest.parent.mkdir(parents=True,exist_ok=True)
                payload=dict(sport=s,event_id=r["event_id"],source="ESPN_FINAL_BOXSCORE_PROXY",
                             collected_utc=now.isoformat(),team_metrics=m)
                tmp=dest.with_suffix(".tmp"); tmp.write_text(json.dumps(payload,allow_nan=False)); tmp.replace(dest)
                added+=bool(m)
            except Exception as exc:
                if getattr(getattr(exc,"response",None),"status_code",None) in (401,403,429):
                    return dict(requests=calls,usable=added,status="STOPPED_PROVIDER_LIMIT")
    return dict(requests=calls,usable=added,status="OK")


def load(directory):
    return {(r["sport"],str(r["event_id"])):r["team_metrics"]
            for path in Path(directory).glob("boxscores/*/*.json")
            if (r:=json.loads(path.read_text())).get("source")=="ESPN_FINAL_BOXSCORE_PROXY"}
