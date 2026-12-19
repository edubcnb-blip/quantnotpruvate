"""ParlayAPI private-research fallback. Never publish results or use in public snapshots."""
import os, math
from datetime import datetime, timezone

BASE = "https://parlay-api.com/v1/sports"
SPORTS = {"NBA":"basketball_nba","NFL":"americanfootball_nfl","NHL":"icehockey_nhl",
          "NCAAB":"basketball_ncaab","NCAAF":"americanfootball_ncaaf"}
PROP_SPORTS = {"NBA","NFL","NHL"}

def timestamp(s):
    try:
        t = datetime.fromisoformat(str(s).replace("Z","+00:00"))
        return t.astimezone(timezone.utc) if t.tzinfo else None
    except (ValueError, TypeError): return None

def norm(s): return "".join(c for c in str(s or "").casefold() if c.isalnum())

def match(game, row, now):
    a,b = timestamp(game.get("start")),timestamp(row.get("commence_time"))
    if not a or not b or a <= now or b <= now or abs((a-b).total_seconds())>900: return False
    if row.get("sport_key") != SPORTS.get(game.get("sport")): return False
    teams=game.get("teams",{})
    return all(norm(teams.get(side,{}).get("name")) and
               norm(teams[side]["name"])==norm(row.get(side+"_team")) for side in ("home","away"))

def fresh(t, now):
    t=timestamp(t)
    return t is not None and 0 <= (now-t).total_seconds() <= 900

def number(v): return isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)

def missing_total(game):
    return not any(m.get("market")=="totals" and number(m.get("line")) and
                   number(m.get("decimal_odds_over")) and number(m.get("decimal_odds_under"))
                   for m in game.get("total_markets",[]))

def private_fallback(games, odds_by_sport, props_by_sport, now):
    """Return new private matched rows only; do not mutate existing quotes or predictions."""
    result={}
    for g in games:
        sport=g.get("sport")
        if sport not in SPORTS: continue
        found=[e for e in odds_by_sport.get(sport,[]) if match(g,e,now)]
        if len(found)!=1: continue
        e=found[0]
        q=[]
        if missing_total(g):
            for book in e.get("bookmakers",[]):
                for m in book.get("markets",[]):
                    if m.get("key")!="totals" or not fresh(m.get("last_update") or book.get("last_update"),now): continue
                    outcomes={o.get("name"):o for o in m.get("outcomes",[]) if isinstance(o,dict)}
                    o,u=outcomes.get("Over",{}),outcomes.get("Under",{})
                    if not (number(o.get("point")) and o["point"]==u.get("point") and
                            all(number(x.get("price")) and x["price"]>1 for x in (o,u))): continue
                    q.append({"market":"totals","line":o["point"],"decimal_odds_over":o["price"],"decimal_odds_under":u["price"],
                              "bookmaker":book.get("key"),"source":"ParlayAPI","last_update":m.get("last_update") or book.get("last_update")})
        props=[]
        if sport in PROP_SPORTS and not g.get("player_props"):
            for p in props_by_sport.get(sport,[]):
                if (e.get("id") and p.get("event_id")==e["id"] and p.get("period")=="FULL" and
                    fresh(p.get("last_update"),now) and p.get("player") and p.get("market_key") and
                    number(p.get("line")) and all(number(p.get(k)) and abs(p[k])>=100 for k in ("over_price","under_price"))):
                    props.append(dict(p,source="ParlayAPI"))
        if q or props: result[f"{sport}/{g['id']}"]={"totals":q,"player_props":props}
    return result

def request_board(sport, *, key, session, props=False):
    """One bounded request; never include credentials in query or follow redirects."""
    if sport not in SPORTS or (props and sport not in PROP_SPORTS): raise ValueError("Unsupported sport")
    params={"maxAgeSec":900,"limit":1000} if props else {"regions":"us","markets":"totals","oddsFormat":"decimal"}
    try:
        r=session.get(f"{BASE}/{SPORTS[sport]}/{'props' if props else 'odds'}",
                      params=params,headers={"X-API-Key":key},timeout=15,allow_redirects=False)
        if r.status_code!=200: return None, f"HTTP_{r.status_code}"
        data=r.json()
        if not isinstance(data,list): return None,"INVALID_SHAPE"
        return data,"OK"
    except (OSError,ValueError): return None,"UNAVAILABLE"

def smoke():
    """Single-credit manual auth test. Output only health, never any response data."""
    import requests
    key=os.environ.get("PARLAY_API_KEY","").strip()
    if not key: print("PARLAY_NOT_CONFIGURED"); return 1
    with requests.Session() as session:
        _,status=request_board("NBA",key=key,session=session)
    print("PARLAY_AUTH_"+status)
    return 0 if status=="OK" else 1

if __name__=="__main__": raise SystemExit(smoke())
