"""Collect verified pro finals and compare timestamped model projections with offers."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import sqlite3
import time
from live_pace import norm, numeric
from player_history import SPORTS, init, observations, ingest, final_identity
from pregame_context import stamp


def backfill(output, schedules, path, fetch, limit=60):
    # Team schedules were fetched for form already. Prioritize missing recent games.
    db=sqlite3.connect(path)
    init(db)
    known=set(db.execute("SELECT sport,event_id FROM player_final_events"))
    queue=[]
    now=datetime.now(timezone.utc)
    for g in output["games"]:
        sport=g["sport"]
        if sport not in SPORTS or not stamp(g["start"]):
            continue
        for side in ("away","home"):
            team=str(g["teams"][side]["id"])
            events=schedules.get((sport,team),{})
            recent=sorted(events.values(),key=lambda e:e["start"],reverse=True)
            for rank,e in enumerate(recent[:8]):
                if (sport,e["id"]) not in known:
                    queue.append((rank//4,g["start"],sport,team,rank,e["id"]))
    for r in output.get("player_results",[]):
        start=stamp(r["start_utc"])
        if r["result"] not in ("PENDING","N/A") or not start or not timedelta(hours=2)<now-start<timedelta(days=4):continue
        sport,eid=r["sport"],str(r["event_id"])
        if "teams" not in r:continue
        team=str(r["team_id"])
        schedules.setdefault((sport,team),{})[eid]=dict(sport=sport,id=eid,start=r["start_utc"],teams=r["teams"])
        queue.append((-1,r["start_utc"],sport,team,0,eid))
    attempts=added=0
    deadline=time.monotonic()+120
    seen=set()
    try:
        for _,_,sport,team,_,eid in sorted(queue):
            if attempts>=limit or time.monotonic()>deadline:break
            if (sport,eid) in seen:continue
            seen.add((sport,eid))
            attempts+=1
            try:
                data=fetch(sport,eid)
                observed=datetime.now(timezone.utc)
                identity=final_identity(sport,eid,data,observed)
                e=schedules[sport,team][eid]
                if not identity:continue
                game=dict(e,event_details={"game_clock":{"state":"post"},"final_boxscore_identity":identity,
                         "player_statistics":data.get("boxscore",{}).get("players")})
                ident,rows=observations(game,observed)
                if ident and ingest(db,ident,rows):added+=1
            except (ValueError,KeyError,TypeError,AttributeError,OSError,IndexError):
                continue
        db.commit()
    finally:db.close()
    return {"attempts":attempts,"added":added}


def ledger(output, prior, path, now):
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    init(db)
    def key(r):return r["sport"],str(r["event_id"]),str(r["athlete_id"]),r["market"]
    records={key(r):r for r in prior}
    try:
        for g in output["games"]:
            start=stamp(g.get("start"))
            if g["sport"] not in SPORTS or not start or start<=now:continue
            indexed=defaultdict(list)
            for p in g.get("_candidates",g.get("player_history_research",{}).get("rows",[])):
                indexed[norm(p["player"]),p["market"]].append(p)
            pairs=defaultdict(set)
            for q in g.get("player_props",[]):
                updated=stamp(q.get("updated_utc"))
                line=numeric(q.get("line"))
                if not updated or not timedelta(0)<=now-updated<=timedelta(minutes=30) or line is None:continue
                pairs[norm(q["player"]),q["market"],q["bookmaker"],line].add(q["side"].lower())
            for (name,market,book,line),sides in sorted(pairs.items()):
                matches=indexed[name,market]
                if len(matches)!=1 or not {"over","under"}<=sides:continue
                p=matches[0]
                ts=stamp(p.get("prediction_utc"))
                if not ts or not ts<=now<start or p["projected_stat"]==line:continue
                row={k:p[k] for k in ("sport","event_id","athlete_id","team_id","player","market","start_utc","projected_stat","sample_games","version")}
                row.update(prediction_utc=now.isoformat(),line=line,selection="OVER" if p["projected_stat"]>line else "UNDER",
                           result="PENDING",actual=None,teams={s:{"id":g["teams"][s]["id"]} for s in ("home","away")},matchup=g["matchup"],mode="TRACK_ONLY")
                records.setdefault(key(row),row)
            g["player_calls"]=[r for r in records.values() if r["sport"]==g["sport"] and str(r["event_id"])==str(g["id"]) and stamp(r["start_utc"])==start]
        for r in records.values():
            if stamp(r["start_utc"])>=now:continue
            final=db.execute("""SELECT e.start_utc,o.actual FROM player_final_events e LEFT JOIN player_observations o
              ON e.sport=o.sport AND e.event_id=o.event_id AND o.athlete_id=:athlete_id AND o.market=:market AND o.team_id=:team_id
              WHERE e.sport=:sport AND e.event_id=:event_id AND e.observed_utc<=:now""",dict(r,now=now.isoformat())).fetchone()
            if not final:continue
            actual=final["actual"]
            if stamp(final["start_utc"])!=stamp(r["start_utc"]) or actual is None:
                if r["result"]=="PENDING":r["result"]="N/A"
                continue
            r.update(actual=actual,result="PUSH" if actual==r["line"] else "WIN" if (actual>r["line"])==(r["selection"]=="OVER") else "LOSS")
        return list(records.values())
    finally:db.close()


def restore_offers(output,old,now):
    # A later blocked refresh must not erase previously observed game-day offers.
    def identity(game):
        if not isinstance(game,dict) or game.get("sport") not in SPORTS:
            return None
        try:
            event=game["id"]
            start=stamp(game["start"])
            teams=tuple(game["teams"][s]["id"] for s in ("home","away"))
            if not event or not start or any(not t for t in teams) or str(teams[0])==str(teams[1]):
                return None
            return game["sport"],str(event),start,*map(str,teams)
        except (KeyError,TypeError,AttributeError,ValueError):
            return None
    cached={}
    ambiguous=set()
    for prior in old.get("games",[]):
        ident=identity(prior)
        if ident is None or not isinstance(prior.get("player_props"),list) or not prior["player_props"]:
            continue
        if ident in cached:
            ambiguous.add(ident)
        cached[ident]=prior
    kept=0
    for g in output["games"]:
        ident=identity(g)
        prior=cached.get(ident)
        start=stamp(g.get("start"))
        if not prior or ident in ambiguous or not start or start<=now or g["player_props"]:continue
        if g["player_props_status"] not in ("QUOTA_GUARD","VERIFICATION_WINDOW_CLOSED","PROVIDER_UNAVAILABLE","ODDS_HTTP_429","API_KEY_REQUIRED"):continue
        for q in prior["player_props"]:
            if not isinstance(q,dict) or not all(q.get(k) for k in ("player","market","bookmaker","side")):
                continue
            updated=stamp(q.get("updated_utc"))
            if updated and timedelta(0)<=now-updated<=timedelta(hours=12):
                g["player_props"].append(dict({k:q.get(k) for k in ("player","market","bookmaker","side","line","decimal_odds","updated_utc","mode")},quote_origin="SAVED_PRIOR_OBSERVATION"))
                kept+=1
        if g["player_props"]:g["player_props_status"]="SAVED"
    fresh_count=0
    total_count=0
    for g in output["games"]:
        start=stamp(g.get("start"))
        for q in g.get("player_props",[]):
            updated=stamp(q.get("updated_utc"))
            price=q.get("decimal_odds")
            valid=bool(start and updated and updated<=now<start and now-updated<=timedelta(minutes=30)
                       and type(price) in (int,float) and 1<price<float("inf"))
            q["odds_fresh"]=valid
            q["quote_status"]=("PROVIDER_UPDATE_FRESH" if valid else "STALE_OR_UNVERIFIED_UPDATE")
            fresh_count+=int(valid)
            total_count+=1
    output["player_props_health"].update(saved_offers=kept,offers_count=total_count,
        game_status_counts=dict(Counter(g.get("player_props_status","UNKNOWN") for g in output["games"])),
        fresh_offer_rows=fresh_count,stale_or_unverified_offer_rows=total_count-fresh_count)
