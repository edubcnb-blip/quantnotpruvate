"""Verified box-score history and odds-blind athlete projections.

Uses only existing ESPN game summaries, no roster, odds, or new network calls.
A past team association is not a verified current roster or confirmed lineup.
"""
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import mean
import math
import re
import sqlite3

from live_pace import norm,numeric,player_values,stat_number
from pregame_context import stamp

SPORTS=("NBA","NFL","NHL")
VERSION="player_history_v1"
DISPLAY_MAX=24


def final_identity(sport,event_id,payload,observed_at):
    if sport not in SPORTS: return None
    try:
        header=payload.get("header") or {}
        if header.get("id") is not None and str(header["id"])!=str(event_id): return None
        comp=header["competitions"][0]
        status=comp["status"]["type"]
        start=stamp(comp.get("date") or comp.get("startDate"))
        observed=stamp(observed_at)
        if str(comp.get("id"))!=str(event_id) or status.get("state")!="post" or status.get("completed") is not True or not start or not observed or observed<=start:
            return None
        teams={}
        for c in comp["competitors"]:
            side=c.get("homeAway")
            tid=(c.get("team") or {}).get("id") or c.get("id")
            if side not in ("home","away") or side in teams or not tid:return None
            teams[side]=str(tid)
        if set(teams)!={"home","away"} or teams["home"]==teams["away"]:return None
        return dict(sport=sport,event_id=str(event_id),start_utc=start.isoformat(),observed_utc=observed.isoformat(),
                    home_id=teams["home"],away_id=teams["away"],source="ESPN_COMPLETED_SUMMARY")
    except (KeyError,IndexError,TypeError,AttributeError):return None


def exact_final(game,identity,now):
    if not isinstance(identity,dict) or identity.get("source")!="ESPN_COMPLETED_SUMMARY":return False
    teams=game.get("teams") or {}
    start,seen,now=stamp(identity.get("start_utc")),stamp(identity.get("observed_utc")),stamp(now)
    return bool(start and seen and now and start<seen<=now and stamp(game.get("start"))==start
        and game.get("sport")==identity.get("sport") and str(game.get("id"))==str(identity.get("event_id"))
        and str(teams.get("home",{}).get("id"))==identity.get("home_id")
        and str(teams.get("away",{}).get("id"))==identity.get("away_id"))


def minutes(value):
    if isinstance(value,str) and re.fullmatch(r"\d+:\d{2}",value):
        m,s=map(int,value.split(":"));return m+s/60 if s<60 else None
    return numeric(value)


def exposure(sport,group,stats):
    if sport=="NBA":
        return minutes(stats.get("MIN",stats.get("MINUTES"))),"minutes"
    if sport=="NHL":
        return minutes(stats.get("TOI",stats.get("TIMEONICE"))),"time_on_ice_minutes"
    if sport=="NFL":
        if group=="passing":
            n=stat_number(stats,"ATT","PASSINGATTEMPTS","ATTEMPTS")
            ca=str(stats.get("C/ATT",""))
            if n is None and re.fullmatch(r"\d+/\d+",ca):n=float(ca.split("/")[1])
            return n,"pass_attempts"
        if group=="rushing":return stat_number(stats,"CAR","ATT","RUSHINGATTEMPTS"),"carries"
        if group=="receiving":return stat_number(stats,"TGTS","TGT","TARGETS"),"targets"
    return None,None


def observations(game,now):
    detail=game.get("event_details") or {}
    identity=detail.get("final_boxscore_identity")
    if not exact_final(game,identity,now):return None,[]
    if (detail.get("game_clock") or {}).get("state")!="post":return None,[]
    teams=detail.get("player_statistics")
    if not isinstance(teams,list) or not teams:return None,[]
    sport=game["sport"]; valid_teams={identity["home_id"],identity["away_id"]}
    entries={}; conflicts=set(); athlete_teams=defaultdict(set)
    for team in teams:
        if not isinstance(team,dict):continue
        tid=str((team.get("team") or {}).get("id"))
        if tid not in valid_teams:continue
        for table in team.get("statistics") or []:
            if not isinstance(table,dict):continue
            group=norm(table.get("name") or table.get("type") or "")
            for row in table.get("athletes") or []:
                if not isinstance(row,dict) or row.get("didNotPlay") or row.get("inactive"):continue
                athlete=row.get("athlete") or {}
                aid=athlete.get("id"); player=athlete.get("displayName") or athlete.get("fullName")
                raw=row.get("stats")
                if not aid or not isinstance(player,str) or not isinstance(raw,list):continue
                aid=str(aid)
                athlete_teams[aid].add(tid)
                stats=dict(zip([str(x).upper() for x in table.get("labels",[])],raw))
                stats.update(dict(zip([str(x).upper() for x in table.get("names",[])],raw)))
                amount,kind=exposure(sport,group,stats)
                if amount is None or not math.isfinite(amount) or amount<0:amount=None
                # NBA/NHL explicit zero time does not establish an appearance.
                if sport in ("NBA","NHL") and amount==0:continue
                for market,value in player_values(sport,group,stats).items():
                    if value is None or not math.isfinite(value) or (value<0 and not market.endswith("_yds")):continue
                    k=(aid,market)
                    values=dict(sport=sport,event_id=identity["event_id"],athlete_id=aid,team_id=tid,player=player,market=market,
                                start_utc=identity["start_utc"],observed_utc=identity["observed_utc"],
                                actual=float(value),exposure=amount,exposure_type=kind)
                    if k in entries and (entries[k]["team_id"]!=tid or entries[k]["actual"]!=float(value)):
                        conflicts.add(k)
                    else:entries[k]=values
    result=[r for k,r in entries.items() if k not in conflicts and len(athlete_teams[k[0]])==1]
    # A completely missing box score is not a valid grading event.
    return (identity,result) if result else (None,[])


def projection(rows,now):
    """Point-in-time recency-shrunk comparison with an exposure-based challenger."""
    now=stamp(now)
    eligible=[r for r in rows if stamp(r["start_utc"])<=now-timedelta(hours=24) and stamp(r["observed_utc"])<=now]
    ordered=sorted(eligible,key=lambda r:r["start_utc"],reverse=True)[:20]
    if len(ordered)<4:return None
    sport=ordered[0]["sport"]
    if now-stamp(ordered[0]["start_utc"])>timedelta(days=21 if sport=="NFL" else 7):return None
    recent=ordered[:4]
    baseline=.5*mean(r["actual"] for r in recent)+.5*mean(r["actual"] for r in ordered)
    kinds={r["exposure_type"] for r in ordered if r["exposure"] is not None}
    eligible_exp=[r for r in ordered if r["exposure"] is not None and r["exposure"]>0]
    estimate=exposure_mean=rate=None
    kind=next(iter(kinds)) if len(kinds)==1 and None not in kinds else None
    # Exposure adjustment only with measured positive opportunities on enough games.
    if kind and len(eligible_exp)>=4:
        exp_recent=eligible_exp[:4]
        exposure_mean=.5*mean(r["exposure"] for r in exp_recent)+.5*mean(r["exposure"] for r in eligible_exp)
        rate=.5*sum(r["actual"] for r in exp_recent)/sum(r["exposure"] for r in exp_recent)+.5*sum(r["actual"] for r in eligible_exp)/sum(r["exposure"] for r in eligible_exp)
        estimate=exposure_mean*rate
    return dict(projected_stat=round(estimate if estimate is not None else baseline,3),baseline_stat=round(baseline,3),
                sample_games=len(ordered),exposure_sample=len(eligible_exp),exposure_type=kind,
                historical_exposure=round(exposure_mean,3) if exposure_mean is not None else None,
                rate_per_exposure=round(rate,4) if rate is not None else None,
                method="EXPOSURE_SHRINKAGE" if estimate is not None else "RECENCY_SHRINKAGE",
                participation="CURRENT_ROSTER_AND_PLAYING_TIME_UNVERIFIED",mode="TRACK_ONLY",version=VERSION)


def init(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS player_final_events(sport TEXT,event_id TEXT,start_utc TEXT,home_id TEXT,away_id TEXT,observed_utc TEXT,
      PRIMARY KEY(sport,event_id));
    CREATE TABLE IF NOT EXISTS player_observations(sport TEXT,event_id TEXT,athlete_id TEXT,team_id TEXT,player TEXT,market TEXT,start_utc TEXT,observed_utc TEXT,actual REAL,exposure REAL,exposure_type TEXT,
      PRIMARY KEY(sport,event_id,athlete_id,market));
    CREATE INDEX IF NOT EXISTS player_history_team ON player_observations(sport,team_id,start_utc);
    CREATE TABLE IF NOT EXISTS player_forecasts(sport TEXT,event_id TEXT,athlete_id TEXT,team_id TEXT,player TEXT,market TEXT,start_utc TEXT,prediction_utc TEXT,version TEXT,projected_stat REAL,baseline_stat REAL,sample_games INTEGER,method TEXT,result TEXT DEFAULT 'PENDING',actual REAL,absolute_error REAL,baseline_absolute_error REAL,graded_utc TEXT,
      PRIMARY KEY(sport,event_id,athlete_id,market,version));
    """)


def ingest(db,identity,rows):
    prior=db.execute("SELECT start_utc,home_id,away_id FROM player_final_events WHERE sport=? AND event_id=?",(identity["sport"],identity["event_id"])).fetchone()
    if prior and tuple(prior)!=(identity["start_utc"],identity["home_id"],identity["away_id"]):return 0
    db.execute("""INSERT INTO player_final_events VALUES (:sport,:event_id,:start_utc,:home_id,:away_id,:observed_utc)
               ON CONFLICT(sport,event_id) DO UPDATE SET observed_utc=excluded.observed_utc
               WHERE excluded.observed_utc>=player_final_events.observed_utc""",identity)
    db.executemany("""INSERT INTO player_observations VALUES (:sport,:event_id,:athlete_id,:team_id,:player,:market,:start_utc,:observed_utc,:actual,:exposure,:exposure_type)
                  ON CONFLICT(sport,event_id,athlete_id,market) DO UPDATE SET actual=excluded.actual,observed_utc=excluded.observed_utc,
                  exposure=excluded.exposure,exposure_type=excluded.exposure_type
                  WHERE excluded.start_utc=player_observations.start_utc AND excluded.team_id=player_observations.team_id
                  AND excluded.observed_utc>=player_observations.observed_utc""",rows)
    return len(rows)


def grade(db,now):
    # Original forecast values/timestamp remain immutable. A missing box score is not zero.
    for f in db.execute("""SELECT f.*,e.start_utc AS final_start,e.home_id,e.away_id,
          o.actual AS observed_actual,o.team_id AS observed_team FROM player_forecasts f
          JOIN player_final_events e ON e.sport=f.sport AND e.event_id=f.event_id
          LEFT JOIN player_observations o ON o.sport=f.sport AND o.event_id=f.event_id
          AND o.athlete_id=f.athlete_id AND o.market=f.market
          WHERE f.start_utc<? AND e.observed_utc<=?""",(now,now)).fetchall():
        if f["start_utc"]!=f["final_start"] or f["team_id"] not in (f["home_id"],f["away_id"]):
            result="VOID_IDENTITY_CHANGED";actual=None
        elif f["observed_actual"] is None or f["observed_team"]!=f["team_id"]:
            result="PLAYER_OR_MARKET_NOT_OBSERVED";actual=None
        else:result="GRADED";actual=f["observed_actual"]
        if result==f["result"] and actual==f["actual"]:continue
        db.execute("""UPDATE player_forecasts SET result=?,actual=?,absolute_error=?,baseline_absolute_error=?,graded_utc=?
          WHERE sport=? AND event_id=? AND athlete_id=? AND market=? AND version=?""",
          (result,actual,abs(actual-f["projected_stat"]) if actual is not None else None,
           abs(actual-f["baseline_stat"]) if actual is not None else None,now,
           f["sport"],f["event_id"],f["athlete_id"],f["market"],f["version"]))


def run(output,path,now):
    now=stamp(now)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    try:
        init(db)
        # Persist only complete, identity-matched box scores already collected.
        events=0; collected=0
        for g in output.get("games",[]):
            if g.get("sport") not in SPORTS:continue
            identity,rows=observations(g,now)
            if identity:
                count=ingest(db,identity,rows)
                if count:events+=1;collected+=count
        grade(db,now.isoformat())
        forecast_count=0; cache={}
        for g in output.get("games",[]):
            sport=g.get("sport"); start=stamp(g.get("start"))
            if sport not in SPORTS or not start or start<=now:continue
            # Require the explicitly verified schedule or summary associated with this game.
            source=(g.get("event_details") or {}).get("pregame_context") or g.get("scoreboard_context")
            teams=g.get("teams") or {}
            if not isinstance(source,dict) or source.get("state")!="pre" or str(source.get("event_id"))!=str(g["id"]) or source.get("sport")!=sport or stamp(source.get("start_utc"))!=start:
                continue
            if any(str(teams.get(side,{}).get("id"))!=source.get(side+"_id") for side in ("away","home")):continue
            seen=stamp(source.get("observed_utc"))
            if not seen or not seen<=now<start or now-seen>timedelta(hours=1):continue
            visible=[]
            for side in ("away","home"):
                tid=str(teams[side]["id"]); k=(sport,tid)
                if k not in cache:
                    by_player=defaultdict(list)
                    for r in db.execute("SELECT * FROM player_observations WHERE sport=? AND team_id=? AND start_utc>=? AND start_utc<? AND observed_utc<=? ORDER BY start_utc DESC",
                                        (sport,tid,(now-timedelta(days=150)).isoformat(),(now-timedelta(hours=24)).isoformat(),now.isoformat())):
                        by_player[(r["athlete_id"],r["market"])].append(dict(r))
                    candidates=[]
                    for (aid,market),rows in by_player.items():
                        p=projection(rows,now)
                        if p:candidates.append(dict(p,athlete_id=aid,team_id=tid,player=rows[0]["player"],market=market))
                    # No ranking by betting edge. Favor coverage and deterministic names.
                    cache[k]=sorted(candidates,key=lambda r:(-r["sample_games"],r["player"],r["market"]))
                for p in cache[k]:
                    row=dict(p,sport=sport,event_id=str(g["id"]),start_utc=start.isoformat(),prediction_utc=now.isoformat())
                    db.execute("""INSERT OR IGNORE INTO player_forecasts(sport,event_id,athlete_id,team_id,player,market,start_utc,prediction_utc,version,projected_stat,baseline_stat,sample_games,method)
                       VALUES (:sport,:event_id,:athlete_id,:team_id,:player,:market,:start_utc,:prediction_utc,:version,:projected_stat,:baseline_stat,:sample_games,:method)""",row)
                    visible.append(row)
            # Keep full candidates in memory for exact quote matching only.
            g["_candidates"]=visible
            visible=[p for tid in (str(teams["home"]["id"]),str(teams["away"]["id"])) for p in [x for x in visible if x["team_id"]==tid][:DISPLAY_MAX//2]]
            forecast_count+=len(visible)
            g["player_history_research"]={"generated_utc":now.isoformat(),"status":"RESEARCH_ONLY" if visible else "INSUFFICIENT_OBSERVED_HISTORY",
                "rows":visible,"coverage_note":"Conditional on participation; recent historical team association, not confirmed roster."}
        db.commit()
        counts={r["sport"]:dict(observed_rows=r["observed_rows"],events=r["events"])
                for r in db.execute("SELECT sport,COUNT(*) AS observed_rows,COUNT(DISTINCT event_id) AS events FROM player_observations GROUP BY sport")}
        metrics=[dict(r) for r in db.execute("""SELECT sport,market,COUNT(*) AS forecasts,
          SUM(result='GRADED') AS graded,SUM(result='PENDING') AS pending,SUM(result='PLAYER_OR_MARKET_NOT_OBSERVED') AS unobserved,
          AVG(absolute_error) AS mae,AVG(baseline_absolute_error) AS baseline_mae
          FROM player_forecasts GROUP BY sport,market ORDER BY sport,market""")]
        output["player_history_health"]={"status":"RESEARCH_ONLY","generated_utc":now.isoformat(),
          "completed_boxscores_this_run":events,"rows_observed_this_run":collected,"history_by_sport":counts,
          "current_projection_rows":forecast_count,"metrics":metrics,"storage":"BACKEND_CACHE","additional_requests":0}
        return output["player_history_health"]
    finally:db.close()
