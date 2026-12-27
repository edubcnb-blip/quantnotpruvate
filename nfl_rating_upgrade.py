"""NFL opponent-adjusted rating component; read-only validation, no live routing.

Input: local nflverse schedules CSV (no network here), and optionally the
repository's existing public/outcome_predictions.json or exported locked rows.
No odds, cache mutation, Challenger, prediction rewriting or private ledger.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from dataclasses import dataclass
import numpy as np
import pandas as pd

SOURCE = "https://github.com/nflverse/nfldata/blob/master/data/games.csv"
VERSION = "nfl_margin_component_v1"
EMBARGO = pd.Timedelta(hours=24)
LEAD = pd.Timedelta(hours=1)
HALF_LIFE_DAYS = 365.25 * 1.5
RIDGE = 12.0             # predeclared independent choice, not PitchPredict's undisclosed penalty
FIXED_HFA = 2.1
FIXED_SIGMA = 13.0
BLEND_WEIGHT = .20        # diagnostic only; not an approved weight
VARIANTS = ("raw_margin", "ridge", "decay", "learned_home", "neutral", "estimated_sigma")
NAMES = dict(zip(
    "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LA LAC LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS".split(),
    "Arizona Cardinals|Atlanta Falcons|Baltimore Ravens|Buffalo Bills|Carolina Panthers|Chicago Bears|Cincinnati Bengals|Cleveland Browns|Dallas Cowboys|Denver Broncos|Detroit Lions|Green Bay Packers|Houston Texans|Indianapolis Colts|Jacksonville Jaguars|Kansas City Chiefs|Los Angeles Rams|Los Angeles Chargers|Las Vegas Raiders|Miami Dolphins|Minnesota Vikings|New England Patriots|New Orleans Saints|New York Giants|New York Jets|Philadelphia Eagles|Pittsburgh Steelers|Seattle Seahawks|San Francisco 49ers|Tampa Bay Buccaneers|Tennessee Titans|Washington Commanders".split("|")))
ALIASES = {"OAK":"LV","SD":"LAC","STL":"LA","LAR":"LA","JAC":"JAX","WSH":"WAS"}
TEAMS = sorted(NAMES)
INDEX = {t:i for i,t in enumerate(TEAMS)}

def read_schedule(path):
    d = pd.read_csv(path, dtype={"espn":str,"game_id":str})
    required = {"game_id","season","week","game_type","gameday","gametime","home_team","away_team",
                "home_score","away_score","location","espn"}
    if not required.issubset(d.columns):
        raise ValueError("missing schedule columns")
    d = d.loc[d.game_type.isin(["REG","WC","DIV","CON","SB"])].copy()
    if d.game_id.isna().any() or d.game_id.duplicated().any():
        raise ValueError("missing or duplicate game identity")
    d["home_team"] = d.home_team.replace(ALIASES)
    d["away_team"] = d.away_team.replace(ALIASES)
    d["location"] = d.location.astype(str)
    dates = pd.to_datetime(d.gameday + " " + d.gametime.fillna(""), format="%Y-%m-%d %H:%M", errors="coerce")
    d["kickoff"] = dates.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    for side in ("home","away"):
        d[side+"_score"] = pd.to_numeric(d[side+"_score"],errors="coerce")
    valid = (d.kickoff.notna() & d.home_team.isin(TEAMS) & d.away_team.isin(TEAMS)
             & (d.home_team != d.away_team) & d.location.isin(["Home","Neutral"]))
    d = d.loc[valid].copy()
    for side in ("home","away"):
        x = d[side+"_score"]
        d.loc[~np.isfinite(x) | (x < 0) | (x % 1 != 0),side+"_score"] = np.nan
    return d.sort_values(["kickoff","game_id"]).reset_index(drop=True)

def design(rows):
    a = np.zeros((len(rows),len(TEAMS)))
    i = np.arange(len(rows))
    a[i,rows.home_team.map(INDEX).to_numpy(int)] = 1
    a[i,rows.away_team.map(INDEX).to_numpy(int)] = -1
    return a

@dataclass(frozen=True)
class Ratings:
    team: np.ndarray
    hfa: float
    sigma: float
    neutral: bool
    cutoff: pd.Timestamp
    sample: int

def fit(schedule, asof, variant):
    """All training scores at least 24 hours before forecast time, ten-year lookback."""
    if variant not in VARIANTS:
        raise ValueError("unknown rating variant")
    asof = pd.Timestamp(asof)
    if asof.tzinfo is None:
        raise ValueError("timezone required")
    t = schedule.loc[(schedule.kickoff <= asof-EMBARGO)
                     & (schedule.kickoff >= asof-pd.DateOffset(years=10))
                     & schedule.home_score.notna() & schedule.away_score.notna()]
    counts = pd.concat([t.home_team,t.away_team]).value_counts()
    if len(t)<256 or any(counts.get(team,0)<8 for team in TEAMS):
        return None
    a = design(t)
    y = (t.home_score-t.away_score).to_numpy(float)
    h = (t.location == "Home").to_numpy(float) if variant in ("neutral","estimated_sigma") else np.ones(len(t))
    w = np.ones(len(t))
    if variant not in ("raw_margin","ridge"):
        age = (asof-t.kickoff).dt.total_seconds().to_numpy()/86400
        w = np.exp2(-age/HALF_LIFE_DAYS)
    if variant == "raw_margin":
        team = (a.T @ (w*(y-FIXED_HFA*h))) / (np.abs(a).T @ w)
        # Raw average margin difference is a simple non-opponent-adjusted baseline.
        hfa = FIXED_HFA
    elif variant in ("ridge","decay"):
        team = np.linalg.solve(a.T @ (w[:,None]*a) + RIDGE*np.eye(len(TEAMS)),
                               a.T @ (w*(y-FIXED_HFA*h)))
        hfa = FIXED_HFA
    else:
        x = np.column_stack([a,h])
        penalty = np.diag([RIDGE]*len(TEAMS)+[0.0])
        coefficients = np.linalg.solve(x.T @ (w[:,None]*x) + penalty, x.T @ (w*y))
        team,hfa = coefficients[:-1],float(coefficients[-1])
    sigma = FIXED_SIGMA
    if variant == "estimated_sigma":
        # Weighted training residual RMS, deliberately not claimed calibrated.
        sigma = max(8.,float(np.sqrt(np.average((y-a@team-hfa*h)**2,weights=w))))
    return Ratings(team,hfa,sigma,variant in ("neutral","estimated_sigma"),asof,len(t))

def forecast(model, rows):
    h = (rows.location == "Home").to_numpy(float) if model.neutral else np.ones(len(rows))
    margin = design(rows)@model.team + model.hfa*h
    p = np.array([.5*(1+math.erf(m/(model.sigma*math.sqrt(2)))) for m in margin])
    return margin,p

def metrics(p, actual, margin=None, actual_margin=None):
    p,actual = np.asarray(p,float),np.asarray(actual,float)
    if not len(p): return {"n":0}
    clipped=np.clip(p,1e-7,1-1e-7)
    # NFL ties are excluded from binary probability scoring and reported separately.
    called=p!=.5
    out={"n":len(p),"calls":int(called.sum()),"accuracy":float(np.mean((p[called]>.5)==actual[called])) if called.any() else None,
         "brier":float(np.mean((p-actual)**2)),
         "log_loss":float(np.mean(-actual*np.log(clipped)-(1-actual)*np.log1p(-clipped)))}
    if margin is not None:
        out["margin_mae"]=float(np.mean(np.abs(np.asarray(margin)-np.asarray(actual_margin))))
    return out

def historical(schedule, first=2022, last=2025):
    rows=[]
    ties=0
    target=schedule.loc[schedule.season.between(first,last) & schedule.home_score.notna() & schedule.away_score.notna()]
    for _, week in schedule.loc[schedule.season.between(first,last)].groupby(["season","week"],sort=True):
        # Earliest scheduled kickoff in the whole week, not one late game's cutoff.
        asof=week.kickoff.min()-LEAD
        games=target.loc[target.game_id.isin(week.game_id)]
        ties+=int((games.home_score==games.away_score).sum())
        games=games.loc[games.home_score!=games.away_score]
        if games.empty: continue
        models={v:fit(schedule,asof,v) for v in VARIANTS}
        if any(m is None for m in models.values()): continue
        for i,(_,r) in enumerate(games.iterrows()):
            rows.append({"actual":int(r.home_score>r.away_score),"margin":r.home_score-r.away_score,
                         "game_id":r.game_id,"season":int(r.season)})
        for v,m in models.items():
            margin,p=forecast(m,games)
            for r,z,q in zip(rows[-len(games):],margin,p):
                r[v]=float(q); r[v+"_margin"]=float(z)
    out={"first_season":first,"last_season":last,"evaluated":len(rows),"ties_excluded":ties,
         "unscored_non_ties":len(target)-ties-len(rows),"metrics":{},"by_season":{}}
    for label,subset in [("all",rows)]+[(str(yr),[r for r in rows if r["season"]==yr]) for yr in range(first,last+1)]:
        scores={v:metrics([r[v] for r in subset],[r["actual"] for r in subset],
                         [r[v+"_margin"] for r in subset],[r["margin"] for r in subset]) for v in VARIANTS}
        scores["coin_flip"]=metrics([.5]*len(subset),[r["actual"] for r in subset])
        if label=="all":out["metrics"]=scores
        else:out["by_season"][label]=scores
    return out

def locked_comparison(schedule, ledger):
    if isinstance(ledger,dict):
        corroborated={(str(r.get("event_id")),r.get("start_utc")):r for r in ledger["results"]
                      if r.get("final_identity_verified") is True and r.get("final_start_utc")==r.get("start_utc")}
        data=[]
        for r in ledger["locked_results"]:
            final=corroborated.get((str(r.get("event_id")),r.get("start_utc")))
            data.append(dict(r,verified_crosscheck=bool(final and all(final.get(k)==r.get(k) for k in
                ("home","away","final_home_score","final_away_score")))))
    else: data=ledger # compact read-only export; independently recheck against schedule below
    rows=[]; rejected={}; ties=0; seen=set()
    for r in data:
        if r.get("sport")!="NFL" or r.get("model_version")!="v1.6_raw" or r.get("result") not in ("CORRECT","INCORRECT","TIE"): continue
        def reject(reason): rejected[reason]=rejected.get(reason,0)+1
        start,asof,observed,cutoff=(pd.to_datetime(r.get(k),utc=True,errors="coerce") for k in ("start_utc","prediction_utc","observed_utc","cutoff_utc"))
        if any(pd.isna(t) for t in (start,asof,observed,cutoff)) or not asof<=observed<=cutoff==start-LEAD or r.get("locked") is not True:
            reject("INVALID_LOCK");continue
        eid=str(r["event_id"])
        if eid in seen: reject("DUPLICATE_LOCK");continue
        seen.add(eid)
        m=schedule.loc[(schedule.espn==eid)&(schedule.kickoff==start)]
        if len(m)!=1: reject("EVENT_TIME_MISMATCH");continue
        g=m.iloc[0]
        if (not r.get("verified_crosscheck") or NAMES[g.home_team]!=r.get("home") or NAMES[g.away_team]!=r.get("away")
            or g.home_score!=r.get("final_home_score") or g.away_score!=r.get("final_away_score")):
            reject("FINAL_OR_TEAM_MISMATCH");continue
        if g.home_score==g.away_score: ties+=1; continue
        p=r.get("raw_home_probability")
        if not isinstance(p,(float,int)) or not 0<=p<=1:reject("INVALID_PROBABILITY");continue
        # Predeclared final variant; never select weights from these locks.
        model=fit(schedule,asof,"estimated_sigma")
        if model is None:reject("INSUFFICIENT_HISTORY");continue
        margin,prob=forecast(model,m)
        q=float(prob[0])
        rows.append({"champion":p,"rating":q,"blend":(1-BLEND_WEIGHT)*p+BLEND_WEIGHT*q,
                     "actual":int(g.home_score>g.away_score)})
    return {"matched_non_ties":len(rows),"ties_excluded":ties,"rejected":rejected,"blend_weight":BLEND_WEIGHT,
            "metrics":{k:metrics([r[k] for r in rows],[r["actual"] for r in rows]) for k in ("champion","rating","blend")},
            "decision":"DIAGNOSTIC_ONLY_NO_ACTIVATION",
            "note":"Retrospective feature reconstruction at actual locked forecast timestamps; schedule final data is a current snapshot, not a certified historical availability archive."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schedule",required=True,type=Path)
    parser.add_argument("--ledger",type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--first",type=int,default=2022)
    parser.add_argument("--last",type=int,default=2025)
    args=parser.parse_args()
    s=read_schedule(args.schedule)
    report={"version":VERSION,"source":SOURCE,"input_sha256":hashlib.sha256(args.schedule.read_bytes()).hexdigest(),
            "provider_requests":0,"mode":"OFFLINE_DIAGNOSTIC","historical":historical(s,args.first,args.last)}
    if args.ledger:report["locked_comparison"]=locked_comparison(s,json.loads(args.ledger.read_text()))
    # A new output path is mandatory; do not overwrite historical or other files.
    with args.output.open("x",encoding="utf-8") as out:
        out.write(json.dumps(report,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()
