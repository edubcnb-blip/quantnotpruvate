"""Optional capped provider calls for verified full and half/period game totals."""
import os
from player_props import BASE, matching_events, timestamp
from totals_engine import MARKETS, provider_totals

PROVIDER_SPORT = {"NBA":"basketball_nba","NCAAB":"basketball_ncaab",
                  "NFL":"americanfootball_nfl","NCAAF":"americanfootball_ncaaf","NHL":"icehockey_nhl"}

def enrich_total_quotes(games, session, now, *, key=None, max_events=None):
    key=(key if key is not None else os.getenv("ODDS_API_KEY","")).strip()
    try:
        cap=int(max_events if max_events is not None else os.getenv("TOTALS_ODDS_MAX_EVENTS","0"))
    except (TypeError,ValueError):
        cap=0
    cap=max(0,min(cap,20))
    health={"status":"NOT_CONFIGURED" if not key else "DISABLED_QUOTA_GUARD" if not cap else "CHECKED",
            "event_requests":0,"catalog_requests":0}
    if not key or not cap:
        return health
    eligible=sorted((g for g in games if timestamp(str(g["date"]))>now),key=lambda g:str(g["date"]))
    catalogs={}
    for g in eligible:
        if health["event_requests"]>=cap:
            break
        sport=g["sport"]
        if sport not in PROVIDER_SPORT:
            continue
        provider=PROVIDER_SPORT[sport]
        try:
            if sport not in catalogs:
                health["catalog_requests"]+=1
                r=session.get(BASE+"/"+provider+"/events",headers={"x-api-key":key},timeout=15)
                if r.status_code in (401,429):
                    health["status"]=f"ODDS_HTTP_{r.status_code}"
                    break
                catalogs[sport]=r.json() if r.ok else []
            event={"teams":{"home":{"name":g["home"]},"away":{"name":g["away"]}}}
            matches=matching_events(event,catalogs[sport],timestamp(str(g["date"])))
            if len(matches)!=1:
                continue
            health["event_requests"]+=1
            r=session.get(BASE+"/"+provider+"/events/"+matches[0]["id"]+"/odds",
                params={"regions":"us","markets":",".join(MARKETS[sport]),"oddsFormat":"decimal"},
                headers={"x-api-key":key},timeout=15)
            if r.status_code in (401,429):
                health["status"]=f"ODDS_HTTP_{r.status_code}"
                break
            if r.ok:
                g.setdefault("total_markets",[]).extend(provider_totals(sport,r.json()))
        except Exception:
            # Redacted, do not expose provider URLs or keys.
            health["status"]="PARTIAL_PROVIDER_ERROR"
    return health
