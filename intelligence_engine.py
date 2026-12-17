"""Odds-blind, track-only challenger research and immutable pregame audit.

Only verified final scores and explicitly identified pregame evidence are used.
No new network request, wager, odds field or model promotion is performed.
"""
from collections import defaultdict
from statistics import mean
import math

import pandas as pd

from outcome_engine import history_frame, utc
from pregame_context import matches,schedule_rest

VERSION = "intelligence_v1"
SPORTS = ("NBA", "NFL", "NHL", "NCAAB", "NCAAF")
EMBARGO = pd.Timedelta(hours=24)
MODEL = "ELO_SHRUNK"
MISSING_FEATURES = ("confirmed_lineups", "projected_minutes_usage", "travel",
                    "weather", "coaching_game_script", "verified_milestones")


def valid_p(p):
    return isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p) and 0 <= p <= 1


def key(r):
    return str(r["sport"]), str(r["event_id"])


def first_key(r):
    return (*key(r), r["version"], r["model"])


def elo_probability(home, away):
    return 1 / (1 + 10 ** ((away-home)/400))


def update_rating(ratings,games,r):
    s=str(r["sport"])
    a,b=(s,str(r["home_id"])),(s,str(r["away_id"]))
    if a==b or s not in SPORTS: return
    ha,aa=ratings[a],ratings[b]
    x,y=float(r["home_score"]),float(r["away_score"])
    actual=1. if x>y else 0. if x<y else .5
    delta=20*(actual-elo_probability(ha,aa))
    ratings[a],ratings[b]=ha+delta,aa-delta
    games[a].append((r["date"],x,y,"home",aa))
    games[b].append((r["date"],y,x,"away",ha))


def shrunk_probability(ratings,games,home,away):
    n,m=len(games[home]),len(games[away])
    if min(n,m)<3: return None
    hr=1500+(ratings[home]-1500)*n/(n+10)
    ar=1500+(ratings[away]-1500)*m/(m+10)
    return elo_probability(hr,ar)


def team_state(history,now):
    """Score-only opponent-strength ratings with conservative completion embargo."""
    ratings=defaultdict(lambda:1500.)
    games=defaultdict(list)
    h=history_frame(history)
    for r in h[h.date<=now-EMBARGO].to_dict("records"):
        update_rating(ratings,games,r)
    return ratings,games


def chronological_elo(history,now):
    """Point-in-time Elo predictions for historical rows; O(n) after sorting.

    Retrospective research only, not the recorded prediction ledger.
    Each probability is generated using outcomes available at that game's
    event start minus the same conservative 24-hour embargo.
    """
    h=history_frame(history)
    rows=h[h.date<=utc(now)-EMBARGO].to_dict("records")
    ratings=defaultdict(lambda:1500.)
    games=defaultdict(list)
    cursor=0
    forecasts={}
    for r in rows:
        while cursor<len(rows) and rows[cursor]["date"]<=r["date"]-EMBARGO:
            update_rating(ratings,games,rows[cursor])
            cursor+=1
        s,e=key(r)
        p=shrunk_probability(ratings,games,(s,str(r["home_id"])),(s,str(r["away_id"])))
        if p is not None and r["home_score"]!=r["away_score"]:
            forecasts[(s,e)]=p
    return forecasts


def evidence(rows, now, venue):
    if not rows: return {"sample":0}
    def wins(sample):
        return sum(1 if r[1]>r[2] else .5 if r[1]==r[2] else 0 for r in sample)
    def summarize(sample):
        return {"sample":len(sample), "win_rate":wins(sample)/len(sample),
                "average_margin":mean(r[1]-r[2] for r in sample)}
    recent = rows[-4:]
    split = [r for r in rows if r[3]==venue]
    return {"sample":len(rows),"last_4":summarize(recent),"overall":summarize(rows),
            "venue_split":summarize(split) if split else None,
            "strength_of_schedule_elo":mean(r[4] for r in rows),
            "rest_hours_since_start":(now-rows[-1][0]).total_seconds()/3600,
            "shrunk_recent_win_rate":(wins(recent)+4*wins(rows)/len(rows))/(len(recent)+4)}


def validation(game, observed, now, summary_records=None, rest=None):
    """Distinguish fresh schedule identity from reported injuries and confirmed lineups."""
    schedule=game.get("scoreboard_context")
    schedule_ok=matches(schedule,game,now) and schedule.get("source")=="ESPN_SCOREBOARD"
    source=(summary_records or {}).get(key(game))
    if source is None:
        match=observed.get(key(game)) or {}
        source=(match.get("event_details") or {}).get("pregame_context")
    summary_ok=matches(source,game,now) and source.get("source")=="ESPN_EVENT_SUMMARY"
    groups=source.get("injury_report_groups") if summary_ok else None
    groups=groups if isinstance(groups,int) and not isinstance(groups,bool) and groups>=0 else None
    flags=list(MISSING_FEATURES)
    if not schedule_ok: flags.append("scoreboard_context_unavailable")
    if not summary_ok: flags.append("event_summary_unavailable_or_stale")
    if groups is None: flags.append("injury_report_unavailable")
    # Even a list with no reported injuries does not establish every player's availability.
    flags.append("player_availability_not_confirmed")
    return {"status":"PARTIAL" if groups is not None else "SCHEDULE_ONLY" if schedule_ok or summary_ok else "UNAVAILABLE",
            "schedule_verified":bool(schedule_ok or summary_ok),"scoreboard_source_utc":schedule["observed_utc"] if schedule_ok else None,
            "summary_verified":bool(summary_ok),"injury_report_groups":groups,
            "reported_injuries":source.get("reported_injuries",[]) if summary_ok else [],
            "source_utc":source["observed_utc"] if summary_ok else schedule["observed_utc"] if schedule_ok else None,
            "venue":schedule.get("venue") if schedule_ok else None,"neutral_site":schedule.get("neutral_site") if schedule_ok else None,
            "schedule_rest":rest,"unverified":flags,"requires_final_recheck":True,
            "invalidation_conditions":["event identity or start changes","source becomes stale",
                                       "material injury or lineup change","model assumptions no longer supported"]}


def grade(ledger, history, now):
    finals = {key(r):r for r in history_frame(history).to_dict("records") if r["date"]<now}
    for row in ledger.values():
        final = finals.get(key(row))
        if final is None or utc(row["start_utc"])>=now: continue
        # Refuse a recycled/rescheduled event ID or a mismatched team.
        if (str(final["home_id"])!=row["home_id"] or str(final["away_id"])!=row["away_id"]
                or final["date"]!=utc(row["start_utc"])):
            if row.get("result")=="PENDING": row.update(result="VOID_IDENTITY_OR_SCHEDULE_CHANGED")
            continue
        h,a=float(final["home_score"]),float(final["away_score"])
        if h==a:
            row.update(result="TIE",brier=None,actual_home_win=None,graded_utc=now.isoformat())
        else:
            y=int(h>a); p=row["raw_home_probability"]
            outcome="NO_CALL" if p==.5 else "CORRECT" if (p>.5)==bool(y) else "INCORRECT"
            row.update(result=outcome,actual_home_win=y,brier=(p-y)**2,
                       actual_score=[a,h], graded_utc=now.isoformat(), empirical_brier=(row["empirical_home_probability"]-y)**2
                       if row.get("empirical_home_probability") is not None else None,
                       error_review="REVIEW_REQUIRED_NO_CAUSAL_ATTRIBUTION" if outcome=="INCORRECT" else None)


def probability_bin(p):
    return min(9,int(p*10))


def calibration(prior, sport, model, p):
    # Only already recorded and graded real pregame forecasts, not retrospective fits.
    observations=[r for r in prior if r["sport"]==sport and r["model"]==model and r["version"]==VERSION
                  and r.get("actual_home_win") in (0,1) and valid_p(r.get("raw_home_probability"))]
    in_bin=[r for r in observations if probability_bin(r["raw_home_probability"])==probability_bin(p)]
    n=len(in_bin)
    # Beta(2,2) regularization; no claim of validated calibration on small samples.
    estimate=(sum(r["actual_home_win"] for r in in_bin)+2)/(n+4) if len(observations)>=100 and n>=30 else None
    return estimate, len(observations), n


def metrics(rows):
    graded=[r for r in rows if r.get("actual_home_win") in (0,1)]
    calls=[r for r in graded if r.get("result") in ("CORRECT","INCORRECT")]
    calibrated=[r for r in graded if r.get("empirical_brier") is not None]
    return {"graded":len(graded),"correct":sum(r["result"]=="CORRECT" for r in calls),
            "incorrect":sum(r["result"]=="INCORRECT" for r in calls),
            "ties":sum(r.get("result")=="TIE" for r in rows),
            "voids":sum(r.get("result")=="VOID_IDENTITY_OR_SCHEDULE_CHANGED" for r in rows),
            "pending":sum(r.get("result")=="PENDING" for r in rows),
            "accuracy":sum(r["result"]=="CORRECT" for r in calls)/len(calls) if calls else None,
            "brier":mean(r["brier"] for r in graded) if graded else None,
            "baseline_brier":.25 if graded else None,"empirical_graded":len(calibrated),
            "empirical_brier":mean(r["empirical_brier"] for r in calibrated) if calibrated else None,
            "reliability":[{"bin":i,"count":len(group),"mean_raw":mean(r["raw_home_probability"] for r in group),
                           "actual_home_win_rate":mean(r["actual_home_win"] for r in group)}
                           for i in range(10) if (group:=[r for r in graded if probability_bin(r["raw_home_probability"])==i])]}


def joint_bounds(probabilities):
    """Mathematical bounds only. No independence claim, EV or automatic slip."""
    if len(probabilities) not in (2,3) or not all(valid_p(p) for p in probabilities):
        return None
    return {"lower":max(0.,sum(probabilities)-len(probabilities)+1),"upper":min(probabilities),
            "independence_assumption":False,"joint_probability":None}


def build_intelligence(upcoming, history, now, sport_snapshot, shadow_forecasts=(), previous=None, summary_records=None):
    now=utc(now)
    prior=(previous or {}).get("ledger",[])
    if not isinstance(prior,list): raise ValueError("Invalid intelligence ledger")
    ledger={first_key(r):dict(r) for r in prior}
    # Calibrate only from records already graded on a prior run (not today's newly joined finals).
    past=list(ledger.values())
    ratings,games=team_state(history,now)
    rest=schedule_rest(upcoming,history_frame(history).to_dict("records"),now)
    observed={key(dict(sport=g["sport"],event_id=g["id"])):g for g in sport_snapshot.get("games",[])
              if "sport" in g and "id" in g}
    shadow=defaultdict(dict)
    for r in shadow_forecasts:
        p=r.get("raw_home_probability")
        if (valid_p(p) and utc(r.get("prediction_utc"))==now and
            r.get("model") in ("LR","RF","GB","ENSEMBLE","ADAPTIVE")):
            shadow[key(r)][r["model"]]=r
    predictions=[]
    for g in upcoming:
        start=utc(g.get("date",g.get("start_utc")))
        s,e=key(g)
        if s not in SPORTS or pd.isna(start) or now>=start: continue
        home,away=(s,str(g["home_id"])),(s,str(g["away_id"]))
        hs,as_=evidence(games[home],now,"home"),evidence(games[away],now,"away")
        models={}
        elo=shrunk_probability(ratings,games,home,away)
        if elo is not None: models[MODEL]=elo
        for name,r in shadow[(s,e)].items():
            if (utc(r.get("start_utc"))==start and r.get("home")==g["home"] and r.get("away")==g["away"]):
                models[name]=r["raw_home_probability"]
        candidate=models.get("ADAPTIVE",models.get(MODEL))
        check=validation(g,observed,now,summary_records,rest.get(key(g)))
        independent=[models[n] for n in (MODEL,"LR","RF","GB") if n in models]
        spread=max(independent)-min(independent) if len(independent)>=2 else None
        direction_agreement=(all(p>.5 for p in independent) or all(p<.5 for p in independent)) if len(independent)>=2 else None
        rows=[]
        for name,p in models.items():
            estimate,n,bn=calibration(past,s,name,p)
            row={"sport":s,"event_id":e,"home":g["home"],"away":g["away"],
                 "home_id":home[1],"away_id":away[1],"model":name,"version":VERSION,
                 "start_utc":start.isoformat(),"prediction_utc":now.isoformat(),"source":"SCORE_ONLY",
                 "raw_home_probability":p,"empirical_home_probability":estimate,
                 "calibration_total":n,"calibration_bin_sample":bn,"result":"PENDING",
                 "brier":None,"actual_home_win":None}
            ledger.setdefault(first_key(row),row.copy())
            rows.append(row)
        primary="ADAPTIVE" if "ADAPTIVE" in models else MODEL if MODEL in models else None
        predictions.append({"sport":s,"event_id":e,"home":g["home"],"away":g["away"],
            "start_utc":start.isoformat(),"prediction_utc":now.isoformat(),"model_rows":rows,
            "primary_challenger":primary,"research_winner":g["home"] if candidate is not None and candidate>.5 else g["away"] if candidate is not None and candidate<.5 else None,
            "model_spread":spread,"direction_agreement":direction_agreement,
            "home_evidence":hs,"away_evidence":as_,"validation":check,
            "confidence_tier":"PASS","confidence_reason":"Final lineups and model calibration are not independently validated; raw challenger forecasts only.",
            "mode":"TRACK_ONLY"})
    grade(ledger,history,now)
    records=list(ledger.values())
    groups=defaultdict(list)
    for r in records: groups[r["sport"]+"/"+r["model"]].append(r)
    coverage={"total":len(predictions),"schedule_verified":sum(r["validation"]["schedule_verified"] for r in predictions),
              "summary_verified":sum(r["validation"]["summary_verified"] for r in predictions),
              "injury_report_available":sum(r["validation"]["injury_report_groups"] is not None for r in predictions),
              "confirmed_lineups":0,"schedule_only":sum(r["validation"]["status"]=="SCHEDULE_ONLY" for r in predictions)}
    return {"version":VERSION,"generated_utc":now.isoformat(),"mode":"TRACK_ONLY","validation_coverage":coverage,
            "predictions":predictions,"ledger":records,
            "performance":{k:metrics(v) for k,v in sorted(groups.items())},
            "missing_data_policy":"No missing values fabricated; no wager, EV, or joint probability enabled."}
