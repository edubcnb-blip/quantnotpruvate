"""NBA-only offline feature audit. No network, forecasts, market or ledger writes.
Inspired by Pirkn/NBA-Game-Outcome-Prediction (MIT); independently implemented.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

VERSION = "nba_matchup_metrics_v1"
LEAD = pd.Timedelta(hours=1)
EMBARGO = pd.Timedelta(hours=24)
BOX_KEYS = ("fg_pct","three_pct","ft_pct","efg","ts","three_rate","ft_rate",
            "orb_rate","tov_rate","ast_rate","steal_rate","block_rate",
            "off_rating","def_rating","net_rating","possessions")
SCORE_KEYS = ("win","margin","scored","allowed")
MIN_TRAIN = 40
MIN_BOX = 3

def _number(v):
    try:
        x=float(str(v).replace(",",""))
        return x if math.isfinite(x) and x>=0 else None
    except (ValueError,TypeError): return None

def _pair(v):
    try:
        a,b=map(_number,str(v).split("-"))
        if a is not None and b is not None and a<=b: return a,b
    except ValueError: pass
    return None,None

def _div(a,b):
    return a/b if a is not None and b is not None and b>0 else None

def nba_box_metrics(stats, points):
    """ESPN team boxscore display values keyed by team ID; no guessed zeroes."""
    raw={}
    for team,s in stats.items():
        fg,fga=_pair(s.get("fieldGoalsMade-fieldGoalsAttempted"))
        th,tha=_pair(s.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"))
        ft,fta=_pair(s.get("freeThrowsMade-freeThrowsAttempted"))
        r=dict(fg=fg,fga=fga,th=th,tha=tha,ft=ft,fta=fta)
        r.update({k:_number(s.get(v)) for k,v in {
            "orb":"offensiveRebounds","drb":"defensiveRebounds","tov":"turnovers",
            "ast":"assists","stl":"steals","blk":"blocks"}.items()})
        raw[team]=r
    if len(raw)!=2 or set(raw)!=set(points): return {}
    def poss(r):
        if any(r[k] is None for k in ("fga","fta","orb","tov")): return None
        p=r["fga"]+.44*r["fta"]-r["orb"]+r["tov"]
        return p if p>0 else None
    ps=[poss(r) for r in raw.values()]
    pace=sum(ps)/2 if all(x is not None for x in ps) else None
    out={}
    for team,r in raw.items():
        opp=next(t for t in raw if t!=team); o=raw[opp]
        fg,fga,th,tha,ft,fta=(r[k] for k in ("fg","fga","th","tha","ft","fta"))
        pts,allowed=_number(points[team]),_number(points[opp])
        if fg is not None and th is not None and (th>fg or (tha is not None and fga is not None and tha>fga)):
            continue
        # Reject inconsistent shot counts instead of silently trusting them.
        if None not in (pts,fg,th,ft) and pts!=2*fg+th+ft: continue
        chance=None if None in (fga,fta,r["tov"]) else fga+.44*fta+r["tov"]
        rebounds=None if None in (r["orb"],o["drb"]) else r["orb"]+o["drb"]
        two_att=None if None in (o["fga"],o["tha"]) else o["fga"]-o["tha"]
        off=_div(100*pts if pts is not None else None,pace)
        deff=_div(100*allowed if allowed is not None else None,pace)
        d=dict(fg_pct=_div(fg,fga),three_pct=_div(th,tha),ft_pct=_div(ft,fta),
               efg=_div(None if None in (fg,th) else fg+.5*th,fga),
               ts=_div(pts,None if None in (fga,fta) else 2*(fga+.44*fta)),
               three_rate=_div(tha,fga),ft_rate=_div(fta,fga),
               orb_rate=_div(r["orb"],rebounds),tov_rate=_div(r["tov"],chance),
               ast_rate=_div(r["ast"],fg),steal_rate=_div(r["stl"],pace),
               block_rate=_div(r["blk"],two_att),off_rating=off,def_rating=deff,
               net_rating=None if None in (off,deff) else off-deff,possessions=pace)
        out[team]={k:v for k,v in d.items() if v is not None and math.isfinite(v) and (v>=0 or k=="net_rating")}
    return out

def _date(value): return pd.to_datetime(value,utc=True,errors="coerce")

def recover_public_ids(history, champion):
    """Retrospective join only: fill absent IDs using independently verified finals.
    Match event, team names, exact start and score; do not override existing IDs.
    """
    by_id=defaultdict(list)
    for r in champion:
        if r.get("sport")=="NBA" and r.get("final_identity_verified") is True:
            by_id[str(r.get("event_id"))].append(r)
    output=[]
    for r in history:
        r=dict(r)
        if r.get("sport")=="NBA" and (not r.get("home_id") or not r.get("away_id")):
            matches=[]
            for c in by_id[str(r.get("event_id"))]:
                if (r.get("home"),r.get("away"))!=(c.get("home"),c.get("away")): continue
                if _date(r.get("date",r.get("start_utc")))!=_date(c.get("start_utc")): continue
                if (_number(r.get("home_score")),_number(r.get("away_score")))!=(_number(c.get("final_home_score")),_number(c.get("final_away_score"))): continue
                if not c.get("final_home_id") or not c.get("final_away_id"): continue
                ids=str(c["final_home_id"]),str(c["final_away_id"])
                if (r.get("home_id") and str(r["home_id"])!=ids[0]) or (r.get("away_id") and str(r["away_id"])!=ids[1]): continue
                matches.append(ids)
            if len(set(matches))==1:
                r["home_id"],r["away_id"]=matches[0]
        output.append(r)
    return output

def normalized(records, now):
    """Strict final score records; reject conflicting duplicate identities."""
    by_id={}; conflicts=set()
    for r in records:
        if r.get("sport")!="NBA": continue
        if r.get("state","post")!="post": continue
        stamp=_date(r.get("date",r.get("start_utc")))
        h,a=(str(r.get(k,"")) for k in ("home_id","away_id"))
        eid=str(r.get("event_id",""))
        p,q=(_number(r.get(k)) for k in ("home_score","away_score"))
        if not eid or eid in ("nan","None") or not h or not a or h==a or h in ("nan","None") or a in ("nan","None") or pd.isna(stamp) or stamp>now-EMBARGO or None in (p,q) or p==q: continue
        item=dict(event_id=eid,date=stamp,home_id=h,away_id=a,home_score=p,away_score=q,
                  neutral_site=str(r.get("neutral_site","")).lower())
        if eid in by_id and any(item[k]!=by_id[eid][k] for k in ("date","home_id","away_id","home_score","away_score")):
            conflicts.add(eid)
        elif eid not in by_id: by_id[eid]=item
    return sorted((r for k,r in by_id.items() if k not in conflicts),key=lambda r:(r["date"],r["event_id"]))

def season(date): return date.year+int(date.month>=7)

class Rating:
    """Two fixed Elo variants. Preseason shrink is applied before expectation."""
    def __init__(self, mov=False):
        self.mov=mov; self.r={}; self.s={}
    def get(self,t,d):
        v=self.r.get(t,1500.)
        return 1500+.75*(v-1500) if self.s.get(t,season(d))!=season(d) else v
    def probability(self,g):
        h,a=g["home_id"],g["away_id"]
        diff=self.get(h,g["date"])-self.get(a,g["date"])
        # Design prior (not fitted): 60 Elo points for non-neutral NBA venue.
        return 1/(1+10**(-max(-2000,min(2000,diff+(0 if g["neutral_site"]=="true" else 60)))/400))
    def update(self,g):
        h,a=g["home_id"],g["away_id"]; d=g["date"]
        rh,ra=self.get(h,d),self.get(a,d); p=self.probability(g)
        margin=g["home_score"]-g["away_score"]; y=int(margin>0)
        gap=(rh-ra)*(1 if y else -1)
        # Adapt source MOV formula; bound K and denominator, preventing singularities.
        k=min(60.,20*(abs(margin)+3)**.8/max(3.,7.5+.006*gap)) if self.mov else 20.
        delta=k*(y-p)
        self.r[h],self.r[a]=rh+delta,ra-delta
        self.s[h]=self.s[a]=season(d)

def mean(rows,key):
    return float(np.mean([r[key] for r in rows]))
def shrink_rate(rows):
    return (sum(r["win"] for r in rows)+2)/(len(rows)+4)
def features(rows,opp,venue,at):
    if len(rows)<3: return None
    current=[r for r in rows if season(r["date"])==season(at)]
    base=current or rows[-3:]
    split=[r for r in base if r["venue"]==venue]
    match=[r for r in rows if r["opp"]==opp][-10:]
    season_match=[r for r in current if r["opp"]==opp]
    streak=0
    for r in reversed(rows):
        if r["win"]!=rows[-1]["win"]: break
        streak+=1 if r["win"] else -1
    vals=[shrink_rate(base),mean(base,"margin"),len(base),shrink_rate(split),
          len(split),shrink_rate(match),len(match),shrink_rate(season_match),
          len(season_match),shrink_rate(split)*shrink_rate(match),streak,
          min(336.,(at-rows[-1]["date"]).total_seconds()/3600)]
    for n in (10,20):
        block=base[-n:]
        vals += [mean(block,k) for k in SCORE_KEYS]+[len(block),float(np.std([r["margin"] for r in block]))]
    return vals
def box_features(rows,at):
    current=[r for r in rows if season(r["date"])==season(at)]
    out=[]
    for n in (10,20):
        block=current[-n:]
        for k in BOX_KEYS:
            v=[r["box"][k] for r in block if k in r["box"] and math.isfinite(r["box"][k])]
            if len(v)<MIN_BOX: return None
            out += [float(np.mean(v)),len(v)]
    return out

def examples(history, now, boxes=None):
    rows=normalized(history,now); boxes=boxes or {}
    teams=defaultdict(list); cursor=0; plain=Rating(); mov=Rating(True)
    result=[]
    for g in rows:
        at=g["date"]-LEAD
        while cursor<len(rows) and rows[cursor]["date"]<=at-EMBARGO:
            r=rows[cursor]; h,a=r["home_id"],r["away_id"]
            b=boxes.get(("NBA",r["event_id"]),{})
            for t,o,pts,allowed,v in ((h,a,r["home_score"],r["away_score"],"home"),(a,h,r["away_score"],r["home_score"],"away")):
                teams[t].append(dict(date=r["date"],opp=o,venue="neutral" if r["neutral_site"]=="true" else v,win=int(pts>allowed),margin=pts-allowed,scored=pts,allowed=allowed,box=b.get(t,{})))
            plain.update(r); mov.update(r); cursor+=1
        h,a=g["home_id"],g["away_id"]
        hr,ar=teams[h],teams[a]
        venue=g["neutral_site"]=="true"
        hf,af=features(hr,a,"neutral" if venue else "home",at),features(ar,h,"neutral" if venue else "away",at)
        if hf is None or af is None: continue
        hp,ap=box_features(hr,at),box_features(ar,at)
        p,q=plain.probability(g),mov.probability(g)
        base=[mean(hr,"win"),mean(ar,"win"),mean(hr,"margin"),mean(ar,"margin"),
              mean(hr,"win")-mean(ar,"win"),mean(hr,"margin")-mean(ar,"margin"),len(hr),len(ar)]
        x=hf+af+[u-v for u,v in zip(hf,af)]+[p,q,int(venue)]
        bx=None if hp is None or ap is None else x+hp+ap+[u-v for u,v in zip(hp,ap)]
        result.append(dict(event_id=g["event_id"],date=g["date"],actual=int(g["home_score"]>g["away_score"]),
                           base=base,x=x,box=bx,plain_elo=p,mov_elo=q))
    return rows,result

def probability(model,x):
    p=model.predict_proba(x)
    return p[:,list(model.classes_).index(1)]

def grade(rows,key):
    if not rows: return {"games":0,"accuracy":None,"brier":None,"log_loss":None,"roc_auc":None,"precision_home":None,"recall_home":None,"calibration":[]}
    y=np.asarray([r["actual"] for r in rows]); p=np.asarray([r[key] for r in rows])
    z=np.clip(p,1e-6,1-1e-6)
    pred=p>=.5
    tp=int(np.sum(pred & (y==1))); fp=int(np.sum(pred & (y==0))); fn=int(np.sum(~pred & (y==1)))
    return dict(games=len(rows),accuracy=float(np.mean(pred==y)),brier=float(np.mean((p-y)**2)),
                log_loss=float(np.mean(-y*np.log(z)-(1-y)*np.log1p(-z))),
                roc_auc=float(roc_auc_score(y,p)) if len(set(y))==2 else None,
                precision_home=_div(tp,tp+fp),recall_home=_div(tp,tp+fn),
                calibration=[dict(lo=i/5,hi=(i+1)/5,n=int(mask.sum()),
                                  mean_probability=float(p[mask].mean()),observed=float(y[mask].mean()))
                             for i in range(5) if (mask:=(p>=i/5)&(p<((i+1)/5) if i<4 else p<=1)).any()])

def paired_brier(rows,name,base):
    if not rows: return None
    by_day=defaultdict(list)
    for r in rows:
        y=r["actual"]; by_day[r["date"].floor("D")].append((r[name]-y)**2-(r[base]-y)**2)
    if len(by_day)<3: return None
    days=list(by_day.values()); rng=np.random.default_rng(42)
    draws=[float(np.mean([v for i in rng.integers(len(days),size=len(days)) for v in days[i]])) for _ in range(1000)]
    lo,hi=np.quantile(draws,[.025,.975])
    return dict(days=len(days),low=float(lo),high=float(hi),interpretation="negative favors candidate")

def assess(history, now, boxes=None, champion=()):
    now=_date(now)
    finals,ex=examples(history,now,boxes)
    lookup={r["event_id"]:r for r in finals}; champion_by_id={}
    for r in champion:
        eid=str(r.get("event_id")); g=lookup.get(eid)
        if not g or r.get("model_version")!="v1.6_raw" or not r.get("model_sha256") or r.get("final_identity_verified") is not True: continue
        if (str(r.get("final_home_id")),str(r.get("final_away_id")))!=(g["home_id"],g["away_id"]): continue
        if (_number(r.get("final_home_score")),_number(r.get("final_away_score")))!=(g["home_score"],g["away_score"]): continue
        at=_date(r.get("prediction_utc")); start=_date(r.get("start_utc"))
        p=_number(r.get("raw_home_probability"))
        if pd.isna(at) or start!=g["date"] or at>start-LEAD or p is None or p>1: continue
        old=champion_by_id.get(eid)
        if old is None or at<old[0]: champion_by_id[eid]=(at,p,r["model_sha256"])
    hashes={v[2] for v in champion_by_id.values()}
    for r in ex:
        if r["event_id"] in champion_by_id and len(hashes)==1:
            r["champion"]=champion_by_id[r["event_id"]][1]
    # Daily outer folds, training labels embargoed at fold start; scaler only fit on train.
    for day in sorted({r["date"].floor("D") for r in ex}):
        train=[r for r in ex if r["date"]<=day-LEAD-EMBARGO]
        test=[r for r in ex if r["date"].floor("D")==day]
        if len(train)<MIN_TRAIN or len({r["actual"] for r in train})<2: continue
        for key,name in (("base","base_lr"),("x","matchup_lr"),("box","box_lr")):
            tr=[r for r in train if r[key] is not None]; te=[r for r in test if r[key] is not None]
            if len(tr)<MIN_TRAIN or len({r["actual"] for r in tr})<2 or not te: continue
            model=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=1000,random_state=42))
            model.fit([r[key] for r in tr],[r["actual"] for r in tr])
            for r,p in zip(te,probability(model,[r[key] for r in te])): r[name]=float(p)
        rc=make_pipeline(StandardScaler(),RidgeClassifier(alpha=10))
        rc.fit([r["x"] for r in train],[r["actual"] for r in train])
        for r,y in zip(test,rc.predict([r["x"] for r in test])): r["ridge_class"]=int(y)
    comparisons={}
    for name,base in (("mov_elo","plain_elo"),("matchup_lr","base_lr"),("box_lr","matchup_lr"),("mov_elo","champion"),("matchup_lr","champion")):
        cohort=[r for r in ex if name in r and base in r]
        comparisons[name+"_vs_"+base]={"candidate":grade(cohort,name),"baseline":grade(cohort,base),"paired_brier_95pct":paired_brier(cohort,name,base)}
    rc=[r for r in ex if "ridge_class" in r]
    return dict(version=VERSION,mode="TRACK_ONLY",generated_utc=now.isoformat(),
                history_games=len(finals),first_game=finals[0]["date"].isoformat() if finals else None,
                last_game=finals[-1]["date"].isoformat() if finals else None,
                feature_eligible_games=len(ex),boxed_feature_games=sum(r["box"] is not None for r in ex),
                champion_hash=next(iter(hashes)) if len(hashes)==1 else None,
                comparisons=comparisons,ridge_classifier={"games":len(rc),"accuracy":float(np.mean([r["ridge_class"]==r["actual"] for r in rc])) if rc else None},
                box_metric_team_games={k:sum(1 for g in finals for side in ("home","away") if k in (boxes or {}).get(("NBA",g["event_id"]),{}).get(g[side+"_id"],{})) for k in BOX_KEYS},
                note="Retrospective research; no promotion or calibrated/market claims. Counts reflect available history, not full schedule.")

def main():
    p=argparse.ArgumentParser(); p.add_argument("--history",default="backend_state/history.csv")
    p.add_argument("--archive",default="audit_archive"); p.add_argument("--champion",default="public/outcome_predictions.json")
    p.add_argument("--output",default="overnight_state/nba_matchup_metrics.json")
    p.add_argument("--as-of",default=None); args=p.parse_args()
    raw=Path(args.history).read_bytes()
    if args.history.endswith(".json"):
        data=json.loads(raw); history=data if isinstance(data,list) else data["games"]
    else:
        from audit_history import merged_history
        history,_=merged_history(args.history,args.archive)
    from audit_boxscores import load
    boxes=load(args.archive)
    champ=[]
    if Path(args.champion).is_file():
        data=json.loads(Path(args.champion).read_bytes()); champ=data if isinstance(data,list) else data["results"]
    if args.history.endswith(".json"): history=recover_public_ids(history,champ)
    report=assess(history,args.as_of or pd.Timestamp.now(tz="UTC"),boxes,champ)
    report["input_sha256"]=hashlib.sha256(raw).hexdigest()
    dest=Path(args.output); dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix(".tmp"); tmp.write_text(json.dumps(report,indent=2,allow_nan=False));tmp.replace(dest)
    print(json.dumps(report,indent=2))
    if not report["feature_eligible_games"]: raise SystemExit("No eligible NBA games")
if __name__=="__main__": main()
