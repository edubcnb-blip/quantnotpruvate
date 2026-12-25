"""Optional capped provider calls for verified full and half/period game totals."""
import os
from player_props import BASE, matching_events, timestamp
from totals_engine import MARKETS, provider_totals, fresh_quote
from verification_policy import ET

PROVIDER_SPORT = {"NBA":"basketball_nba","NCAAB":"basketball_ncaab",
                  "NFL":"americanfootball_nfl","NCAAF":"americanfootball_ncaaf","NHL":"icehockey_nhl"}

def enrich_total_quotes(games, session, now, *, key=None, max_events=None, quota_root="backend_state", final_verification=False):
    key=(key if key is not None else os.getenv("ODDS_API_KEY","")).strip()
    try:
        cap=int(max_events if max_events is not None else (os.getenv("TOTALS_ODDS_MAX_EVENTS") or "5"))
    except (TypeError,ValueError):
        cap=0
    cap=max(0,min(cap,20))
    health={"status":"NOT_CONFIGURED" if not key else "DISABLED_QUOTA_GUARD" if not cap else "CHECKED",
            "event_requests":0,"catalog_requests":0}
    if not key or not cap:
        return health
    from odds_quota import QuotaSession
    session=QuotaSession(session, "totals", root=quota_root, now=now, final_verification=final_verification)
    eligible=sorted((g for g in games if timestamp(str(g["date"]))>now and (not final_verification or timestamp(str(g["date"])).astimezone(ET).date()==now.astimezone(ET).date())),key=lambda g:str(g["date"]))
    # Rotate league priority daily so a busy college slate cannot monopolize the quota.
    leagues=list(PROVIDER_SPORT)
    offset=now.date().toordinal() % len(leagues)
    order=leagues[offset:]+leagues[:offset]
    if max_events is None:
        eligible.sort(key=lambda g:order.index(g["sport"]) if g["sport"] in order else len(order))
    catalogs={}
    for g in eligible:
        if health["event_requests"]>=cap:
            break
        sport=g["sport"]
        if sport not in PROVIDER_SPORT:
            continue
        markets=list(MARKETS[sport])
        if final_verification:
            # Keep directly observed, explicit free-source lines; spend only for missing segments.
            available={q.get("market") for q in g.get("total_markets",[]) if q.get("source")=="ESPN scoreboard" and q.get("line") is not None and fresh_quote(q,now)}
            markets=[m for m in markets if m not in available]
            if not markets: continue
            # Individual segments retain a stable cache identity across report windows.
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
            for bundle in ([m] for m in markets) if final_verification else [markets]:
                if health["event_requests"]>=cap:break
                health["event_requests"]+=1
                r=session.get(BASE+"/"+provider+"/events/"+matches[0]["id"]+"/odds",
                    params={"regions":"us","markets":",".join(bundle),"oddsFormat":"decimal"},
                    headers={"x-api-key":key},timeout=15)
                if r.status_code == 460:
                    health["status"]="VERIFICATION_WINDOW_CLOSED" if r.json().get("status")=="VERIFICATION_WINDOW_CLOSED" else "QUOTA_GUARD"
                    continue
                if r.status_code in (401,429):
                    health["status"]=f"ODDS_HTTP_{r.status_code}"
                    break
                if r.ok:
                    g.setdefault("total_markets",[]).extend(provider_totals(sport,r.json()))
            if health["status"] in ("ODDS_HTTP_401","ODDS_HTTP_429"): break
        except Exception:
            # Redacted, do not expose provider URLs or keys.
            health["status"]="PARTIAL_PROVIDER_ERROR"
    health.update(session.health())
    return health
