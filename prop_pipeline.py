"""NBA research pipeline. Requires verified athlete and opponent IDs."""
import requests
from datetime import datetime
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
