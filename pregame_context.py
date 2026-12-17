"""Evidence-only ESPN pregame context, without odds or additional paid providers.

Schedule, injury reports, lineups and rest are different evidence types. A
scoreboard row is not proof a lineup is confirmed or a player is healthy.
"""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json

MAX_SUMMARY_REQUESTS = 8
FRESHNESS = timedelta(hours=1)
NEAR_START = timedelta(hours=4)


def stamp(value):
    if isinstance(value,datetime):
        d=value
    elif isinstance(value,str):
        try: d=datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError: return None
    else: return None
    return d.astimezone(timezone.utc) if d.tzinfo is not None else None


def key(row):
    return str(row["sport"]),str(row.get("event_id",row.get("id")))


def identity(sport,event_id,competition,observed_at,source):
    """Normalize only explicit identities. Reject duplicate/missing teams."""
    if not isinstance(competition,dict): return None
    if str(competition.get("id"))!=str(event_id): return None
    t=stamp(competition.get("date") or competition.get("startDate"))
    seen=stamp(observed_at)
    status=(competition.get("status") or {}).get("type") or {}
    if not t or not seen or status.get("state")!="pre" or status.get("completed") is True or seen>=t:
        return None
    teams={}
    for c in competition.get("competitors") or []:
        side=c.get("homeAway")
        team=c.get("team") or {}
        tid=team.get("id") or c.get("id")
        if side not in ("home","away") or side in teams or not tid: return None
        teams[side]=str(tid)
    if set(teams)!={"home","away"} or teams["home"]==teams["away"]: return None
    return {"sport":sport,"event_id":str(event_id),"start_utc":t.isoformat(),
            "home_id":teams["home"],"away_id":teams["away"],
            "observed_utc":seen.isoformat(),"source":source,"state":"pre"}


def scoreboard_context(sport,event,observed_at):
    try:
        comp=event["competitions"][0]
        result=identity(sport,event["id"],comp,observed_at,"ESPN_SCOREBOARD")
        if not result: return None
        # A competition and its parent must agree on start and pregame state.
        if stamp(event.get("date"))!=stamp(result["start_utc"]) or (event.get("status") or {}).get("type",{}).get("state")!="pre":
            return None
        venue=comp.get("venue") or {}
        result["venue"]=venue.get("fullName") if isinstance(venue.get("fullName"),str) else None
        result["neutral_site"]=comp.get("neutralSite") if isinstance(comp.get("neutralSite"),bool) else None
        return result
    except (KeyError,IndexError,TypeError,AttributeError):
        return None


def summary_context(sport,event_id,payload,observed_at):
    try:
        header=payload.get("header") or {}
        if header.get("id") is not None and str(header["id"])!=str(event_id): return None
        result=identity(sport,event_id,header["competitions"][0],observed_at,"ESPN_EVENT_SUMMARY")
        if not result: return None
        injuries=payload.get("injuries")
        # A list can be empty or contain team groups. It is not confirmation of availability.
        result["injury_report_groups"]=len(injuries) if isinstance(injuries,list) else None
        reports=[]
        if isinstance(injuries,list):
            for group in injuries:
                if not isinstance(group,dict): continue
                team=group.get("team") or {}
                tid=str(team.get("id"))
                if tid not in (result["home_id"],result["away_id"]): continue
                for item in group.get("injuries") or []:
                    if not isinstance(item,dict): continue
                    player=item.get("athlete") or {}
                    name=player.get("displayName") or player.get("fullName")
                    status=item.get("status")
                    if isinstance(status,dict): status=status.get("name") or status.get("description")
                    if player.get("id") and isinstance(name,str) and isinstance(status,str) and status.strip():
                        reports.append({"team_id":tid,"athlete_id":str(player["id"]),
                                        "player":name,"reported_status":status})
        result["reported_injuries"]=reports
        return result
    except (KeyError,IndexError,TypeError,AttributeError):
        return None


def matches(row,game,now):
    if not isinstance(row,dict) or not row.get("sport") or row.get("event_id") is None: return False
    start,seen=stamp(row.get("start_utc")),stamp(row.get("observed_utc"))
    gstart=stamp(game.get("date",game.get("start_utc")))
    now=stamp(now)
    if not start or not seen or not now: return False
    return (key(row)==key(game) and row.get("state")=="pre" and start==gstart and
            str(row.get("home_id"))==str(game["home_id"]) and
            str(row.get("away_id"))==str(game["away_id"]) and seen<=now<start and now-seen<=FRESHNESS)


def collect_near_term(upcoming,snapshot,cache,now,fetch_summary,clock,limit=MAX_SUMMARY_REQUESTS):
    """Reuse summary records; cap additional public summary requests. No retry on rate limit."""
    now=stamp(now)
    observed={}
    for row in cache if isinstance(cache,list) else []:
        if isinstance(row,dict) and row.get("sport") and row.get("event_id"):
            observed[key(row)]=row
    for g in snapshot.get("games",[]):
        row=(g.get("event_details") or {}).get("pregame_context")
        if isinstance(row,dict):
            k=key(row); prev=observed.get(k)
            if not prev or (stamp(row.get("observed_utc")) or datetime.min.replace(tzinfo=timezone.utc))>(stamp(prev.get("observed_utc")) or datetime.min.replace(tzinfo=timezone.utc)):
                observed[k]=row
    valid={}
    requests=0
    stopped=None
    eligible=0
    for g in sorted(upcoming,key=lambda g:stamp(g.get("date",g.get("start_utc"))) or datetime.max.replace(tzinfo=timezone.utc)):
        k=key(g); start=stamp(g.get("date",g.get("start_utc")))
        existing=observed.get(k)
        if matches(existing,g,now) and existing.get("source")=="ESPN_EVENT_SUMMARY":
            valid[k]=existing
            continue
        if start is None or not now<start<=now+NEAR_START: continue
        eligible+=1
        if requests>=min(MAX_SUMMARY_REQUESTS,max(0,limit)) or stopped: continue
        requests+=1
        try:
            payload=fetch_summary(g["sport"],g["event_id"])
            seen=stamp(clock())
            row=summary_context(g["sport"],g["event_id"],payload,seen)
            if matches(row,g,seen): valid[k]=row
        except Exception as exc:
            status=getattr(getattr(exc,"response",None),"status_code",None)
            if status in (401,403,429):
                stopped="HTTP_"+str(status)
    return valid,{"extra_public_summary_requests":requests,"maximum":min(MAX_SUMMARY_REQUESTS,max(0,limit)),
                 "near_start_missing_summary":eligible,"valid_summary_records":len(valid),"stopped_reason":stopped}


def read_cache(path):
    try:
        data=json.loads(Path(path).read_text())
        return data if isinstance(data,list) else []
    except (OSError,ValueError): return []


def write_cache(path,records):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(list(records.values()),allow_nan=False))
    tmp.replace(path)


def schedule_rest(upcoming,finals,now):
    """Last observed completed game start + intervening scheduled games.

    These are start-to-start gaps, not actual hours of physical recovery.
    No future scheduled event is asserted to have completed.
    """
    now=stamp(now)
    played=defaultdict(list)
    scheduled=defaultdict(list)
    for r in finals:
        t=stamp(r.get("date"))
        if t and t<now:
            for side in ("home_id","away_id"):
                played[(r["sport"],str(r[side]))].append(t)
    for g in upcoming:
        t=stamp(g.get("date",g.get("start_utc")))
        if t and t>now:
            for side in ("home_id","away_id"):
                scheduled[(g["sport"],str(g[side]))].append((t,str(g["event_id"])))
    result={}
    for g in upcoming:
        t=stamp(g.get("date",g.get("start_utc")))
        if not t or t<=now:continue
        sides={}
        for side in ("home","away"):
            k=(g["sport"],str(g[side+"_id"]))
            last=max(played[k],default=None)
            intervening=[s for s,e in scheduled[k] if now<s<t and e!=str(g["event_id"])]
            prior=max(intervening,default=last)
            sides[side]={"last_observed_final_start_utc":last.isoformat() if last else None,
                         "intervening_scheduled_games":len(intervening),
                         "projected_gap_hours":round((t-prior).total_seconds()/3600,1) if prior else None,
                         "gap_basis":"PRIOR_SCHEDULED_START" if intervening else "OBSERVED_FINAL_START" if last else "UNAVAILABLE"}
        a,b=sides["home"]["projected_gap_hours"],sides["away"]["projected_gap_hours"]
        result[key(g)]={**sides,"home_minus_away_gap_hours":round(a-b,1) if a is not None and b is not None else None,
                        "interpretation":"START_TO_START_ONLY_NOT_CONFIRMED_RECOVERY"}
    return result
