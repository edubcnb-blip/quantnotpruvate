"""Track recorded pregame player thresholds against observed public box scores.

No new network or odds calls. The clock is read from the same ESPN summary as
the box score. Projections are naive game-clock regulation pace, not settlement.
"""
from datetime import datetime, timezone
import math
import re
import sqlite3
import unicodedata

PERIODS = {"NBA": (4,12), "NFL": (4,15), "NHL": (3,20)}

def parse_time(value):
    try:
        t=datetime.fromisoformat(str(value).replace("Z","+00:00"))
        return t.astimezone(timezone.utc) if t.tzinfo else None
    except (ValueError, TypeError):
        return None

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",str(s)).casefold() if c.isalnum())

def numeric(v):
    if isinstance(v,bool) or v is None: return None
    try:
        n=float(v)
        return n if math.isfinite(n) else None
    except (ValueError, TypeError):
        return None

def clock_pace(sport, clock):
    if sport not in PERIODS or clock.get("state")!="in": return None,False
    periods,minutes=PERIODS[sport]
    p=clock.get("period")
    if not isinstance(p,int) or isinstance(p,bool) or p<1: return None,False
    if p>periods: return None,True
    value=str(clock.get("clock","")).strip()
    parts=re.fullmatch(r"(\d{1,2}):(\d{2}(?:\.\d+)?)",value)
    if parts: mins,secs=float(parts[1]),float(parts[2])
    elif re.fullmatch(r"\d{1,2}(?:\.\d+)?",value): mins,secs=0,float(value)
    else: return None,False
    remain=mins+secs/60
    if secs>=60 or not 0<=remain<=minutes: return None,False
    elapsed=(p-1)*minutes+minutes-remain
    return (elapsed/(periods*minutes) if elapsed>=periods*minutes/8 else None),False

def stat_number(stats,*keys):
    for k in keys:
        if k in stats:
            v=numeric(stats[k])
            if v is not None: return v
    return None

def player_values(sport, group, stats):
    def v(*labels): return stat_number(stats,*labels)
    if sport=="NBA":
        mapping={"player_points":v("PTS","POINTS"),"player_rebounds":v("REB","REBOUNDS"),
                 "player_assists":v("AST","ASSISTS"),"player_steals":v("STL","STEALS"),
                 "player_blocks":v("BLK","BLOCKS")}
        threes=v("3PM","THREEPOINTFIELDGOALSMADE")
        if threes is None and re.fullmatch(r"\d+-\d+",str(stats.get("3PT",""))):
            threes=float(stats["3PT"].split("-")[0])
        mapping["player_threes"]=threes
        parts=[mapping[k] for k in ("player_points","player_rebounds","player_assists")]
        mapping["player_points_rebounds_assists"]=sum(parts) if all(x is not None for x in parts) else None
        return mapping
    if sport=="NFL":
        if group=="passing":
            comp=v("CMP","COMPLETIONS")
            ca=stats.get("C/ATT")
            if comp is None and re.fullmatch(r"\d+/\d+",str(ca)): comp=float(ca.split("/")[0])
            return {"player_pass_yds":v("YDS","YARDS"),"player_pass_completions":comp,
                    "player_pass_tds":v("TD","TOUCHDOWNS"),"player_pass_interceptions":v("INT","INTERCEPTIONS")}
        if group=="rushing": return {"player_rush_yds":v("YDS","YARDS"),"player_rush_tds":v("TD","TOUCHDOWNS")}
        if group=="receiving": return {"player_reception_yds":v("YDS","YARDS"),"player_receptions":v("REC","RECEPTIONS"),"player_reception_tds":v("TD","TOUCHDOWNS")}
    if sport=="NHL":
        if group in ("goalies","goaltenders"): return {"player_total_saves":v("SV","SAVES")}
        if group in ("forwards","defensemen","defense","skaters"):
            goals,assists=v("G","GOALS"),v("A","ASSISTS")
            pts=v("PTS","POINTS")
            return {"player_goals":goals,"player_assists":assists,"player_points":pts if pts is not None else goals+assists if goals is not None and assists is not None else None,"player_shots_on_goal":v("S","SOG","SHOTS","SHOTSONGOAL")}
    return {}

def extract_stats(sport, teams):
    found={}
    for team in teams or []:
        if not isinstance(team,dict): continue
        for table in team.get("statistics",[]) or []:
            if not isinstance(table,dict): continue
            group=norm(table.get("name") or table.get("type") or "")
            for row in table.get("athletes",[]) or []:
                if not isinstance(row,dict): continue
                athlete=row.get("athlete") or {}
                name=athlete.get("displayName") or athlete.get("fullName")
                aid=athlete.get("id")
                if row.get("didNotPlay") or row.get("inactive") or not name or aid is None: continue
                values=row.get("stats")
                if not isinstance(values,list): continue
                stats=dict(zip([str(x).upper() for x in table.get("labels",[])],values))
                stats.update({str(x).upper():y for x,y in zip(table.get("names",[]),values)})
                entry=found.setdefault(norm(name),{}).setdefault(str(aid),{})
                for market,value in player_values(sport,group,stats).items():
                    if value is not None and (value>=0 or market.endswith("_yds")):
                        entry[market]=value
    # Exact normalized name and one unique athlete ID; skip ambiguous names.
    return {n:next(iter(ids.values())) for n,ids in found.items() if len(ids)==1}

def recorded_targets(db,game,start):
    # Paired sides of the same line/book/observation; use latest matching pregame observation.
    records=db.execute("""SELECT player,market,book,observed,line FROM prop_quotes
       WHERE event=? AND observed<? AND line>0 AND lower(side) IN ('over','under')
       GROUP BY player,market,book,observed,line HAVING COUNT(DISTINCT lower(side))=2
       ORDER BY observed DESC,book,line""",(game["sport"]+":"+str(game["id"]), start.isoformat())).fetchall()
    result={}
    for player,market,book,observed,line in records:
        stamp=parse_time(observed)
        if stamp is None or stamp>=start or not math.isfinite(line): continue
        result.setdefault((norm(player),market),(player,market,observed,line))
    return list(result.values())

def enrich_live_player_pace(output,path):
    db=sqlite3.connect(path)
    try:
        for game in output.get("games",[]):
            sport=game.get("sport")
            if sport not in PERIODS: continue
            detail=game.get("event_details") or {}
            clock=detail.get("game_clock") or {}
            if clock.get("state")!="in": continue
            start=parse_time(game.get("start"))
            observed=parse_time(detail.get("collected_utc"))
            if start is None or observed is None or observed<start: continue
            fraction,overtime=clock_pace(sport,clock)
            stats=extract_stats(sport,detail.get("player_statistics"))
            rows=[]
            for player,market,stamp,line in recorded_targets(db,game,start):
                current=stats.get(norm(player),{}).get(market)
                if current is None: continue
                projection=round(current/fraction,2) if fraction else None
                status=("ABOVE_TARGET_NOW" if current>line else "OVERTIME" if overtime else
                        "NO_PACE" if projection is None else "NEAR_TARGET" if abs(projection-line)<0.1 else
                        "ON_PACE_OVER" if projection>line else "ON_PACE_UNDER")
                rows.append(dict(player=player,market=market,line=line,current=current,projected=projection,
                                 target_observed_utc=stamp,status=status))
            rows.sort(key=lambda r:(r["player"].casefold(),r["market"]))
            game["live_player_pace"]={"observed_utc":observed.isoformat(),"period":clock.get("period"),"clock":clock.get("clock"),"rows":rows}
    finally:
        db.close()
