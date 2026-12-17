"""NBA research pipeline. Requires verified athlete and opponent IDs."""
import requests
from datetime import datetime, timezone
from pathlib import Path
import json
from player_shadow import project
from statistics import mean
from prop_analytics import analyze, MARKETS, timestamp

BASE="https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
def get(session,path,**params):
    r=session.get(BASE+path,params=params,timeout=15)
    r.raise_for_status()
    return r.json()

def history(session, team_id, athlete_id, cutoff, limit=20):
    schedule=get(session,f"/teams/{team_id}/schedule")
    events=[e for e in schedule.get("events",[]) if timestamp(e["date"])<timestamp(cutoff) and e.get("competitions") and e["competitions"][0].get("status",{}).get("type",{}).get("completed")]
    events.sort(key=lambda e:timestamp(e["date"]),reverse=True)
    rows=[]
    for e in events[:limit]:
        comp=e["competitions"][0]
        teams=comp.get("competitors",[])
        own=next((t for t in teams if str(t["team"]["id"])==str(team_id)),None)
        opp=next((t for t in teams if str(t["team"]["id"])!=str(team_id)),None)
        if not own or not opp: continue
        box=get(session,"/summary",event=e["id"]).get("boxscore",{})
        for group in box.get("players",[]):
            if str(group.get("team",{}).get("id"))!=str(team_id): continue
            for table in group.get("statistics",[]):
                for athlete in table.get("athletes",[]):
                    if str(athlete.get("athlete",{}).get("id"))!=str(athlete_id) or athlete.get("didNotPlay"): continue
                    stats=dict(zip(table.get("labels",[]),athlete.get("stats",[])))
                    try:
                        mins=stats["MIN"]
                        if ":" in mins:
                            m,s=mins.split(":"); mins=float(m)+float(s)/60
                        row=dict(event_id=e["id"],date=e["date"],completed=True,minutes=float(mins),opponent_id=str(opp["team"]["id"]),venue=own.get("homeAway"))
                        for label,key in [("PTS","points"),("REB","rebounds"),("AST","assists"),("STL","steals"),("BLK","blocks")]:
                            if label in stats: row[key]=float(stats[label])
                        if "3PT" in stats: row["threes"]=float(stats["3PT"].split("-")[0])
                        rows.append(row)
                    except (ValueError,KeyError,TypeError): continue
    return rows

def evaluate(offer, rows, cutoff, opponent_id):
    result=analyze(offer,rows,cutoff,str(opponent_id))
    recent=result.get("last_20",{})
    matchup=result.get("opponent_history",{})
    n=recent.get("games",0)
    m=matchup.get("games",0)
    if n>=10 and m>=2:
        baseline=recent["average"]
        # Explicit heuristic shrinkage, not a fitted or validated model.
        weight=m/(m+10)
        result["research_projection"]=baseline+weight*(matchup["average"]-baseline)
        result["opponent_adjustment"]=result["research_projection"]-baseline
        result["projection_method"]="Historical matchup shrinkage; unvalidated"
    else:
        result["research_projection"]=None
    result["recommendation_status"]="TRACK_ONLY_UNVALIDATED"
    return result

def rank_validated(rows):
    """Fail closed: only independently validated, fresh model outputs qualify."""
    eligible=[]
    for row in rows:
        if row.get("validation_status")!="VALIDATED" or row.get("odds_fresh") is not True: continue
        p=row.get("model_probability"); d=row.get("decimal_odds")
        if not isinstance(p,(int,float)) or not isinstance(d,(int,float)) or not 0<p<1 or not 1<d<float("inf"): continue
        ev=p*d-1
        if ev>0: eligible.append(dict(row,expected_value=ev))
    return sorted(eligible,key=lambda r:r["expected_value"],reverse=True)

def enrich_nba(output):
    session=requests.Session()
    roster_cache={}
    history_cache={}
    shadow={}
    as_of=datetime.now(timezone.utc).isoformat()
    def norm(s):
        return "".join(c for c in s.casefold() if c.isalnum())
    for game in output.get("games",[]):
        if game.get("sport")!="NBA" or not game.get("player_props"): continue
        matches={}
        for side in ("home","away"):
            team=str(game["teams"][side]["id"])
            try:
                if team not in roster_cache:
                    data=get(session,f"/teams/{team}/roster")
                    athletes=data.get("athletes",[])
                    roster_cache[team]=[a for item in athletes for a in (item.get("items",[]) if "items" in item else [item])]
                for a in roster_cache[team]:
                    if a.get("id") and a.get("displayName"):
                        matches.setdefault(norm(a["displayName"]),set()).add((team,str(a["id"]),side))
            except (requests.RequestException,ValueError,KeyError,TypeError): continue
        for row in game["player_props"]:
            found=matches.get(norm(row["player"]),set())
            if len(found)!=1:
                row["analytics_status"]="PLAYER_ID_UNRESOLVED"
                continue
            team,athlete,side=next(iter(found))
            key=(team,athlete,game["start"])
            try:
                if key not in history_cache:
                    # Bound work per run to protect scheduled collection.
                    if len(history_cache)>=12:
                        row["analytics_status"]="COLLECTION_LIMIT"
                        continue
                    history_cache[key]=history(session,team,athlete,game["start"])
                opponent=game["teams"]["away" if side=="home" else "home"]["id"]
                research_key=(str(game['id']),athlete,row['market'])
                if research_key not in shadow and timestamp(game['start'])>timestamp(as_of):
                    estimate=project(row['market'],history_cache[key],as_of)
                    if estimate is not None:
                        row["minutes_research"]={k:estimate[k] for k in ("historical_minutes_projection","stat_per_minute","minutes_adjusted_projection","minutes_status")}
                        shadow[research_key]=dict(sport='NBA',event_id=str(game['id']),athlete_id=athlete,
                            player=row['player'],market=row['market'],start_utc=game['start'],prediction_utc=as_of,**estimate)
                if research_key in shadow:
                    row["minutes_research"]={k:shadow[research_key][k] for k in ("historical_minutes_projection","stat_per_minute","minutes_adjusted_projection","minutes_status")}
                result=evaluate(row,history_cache[key],min(timestamp(game["start"]),timestamp(as_of)).isoformat(),opponent)
                row["analytics"]=result
                row["analytics_status"]=result["status"]
                row["baseline_projection"]=result.get("research_projection")
                if row["baseline_projection"] is None and result.get("last_20",{}).get("games",0)>=10:
                    row["baseline_projection"]=result["last_20"]["average"]
                if row["baseline_projection"] is not None:
                    row["baseline_minus_line"]=row["baseline_projection"]-row["line"]
            except (requests.RequestException,ValueError,KeyError,TypeError):
                row["analytics_status"]="HISTORY_UNAVAILABLE"

    try:
        # Store statistical forecasts outside web assets; no new provider requests.
        destination=Path('backend_state/shadow_research')
        destination.mkdir(parents=True,exist_ok=True)
        path=destination/'nba_player_ledger.json'
        prior=json.loads(path.read_text()) if path.exists() else []
        first={(r['event_id'],r['athlete_id'],r['market'],r.get('version','player_shadow_v1')):r for r in prior}
        for key,row in shadow.items():
            if timestamp(row['start_utc'])>timestamp(as_of):
                first.setdefault((*key,row["version"]),row)
        payload=list(first.values())
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(payload,allow_nan=False))
        tmp.replace(path)
        print('NBA player shadow forecast groups:',len(shadow),'pregame ledger rows:',len(first))

    except (OSError, ValueError, KeyError, TypeError) as exc:
        print('NBA_PLAYER_SHADOW_FAILED',type(exc).__name__)
