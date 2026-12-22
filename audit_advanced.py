"""Point-in-time advanced features and model candidates. No production writes."""
from collections import defaultdict
import math
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from audit_features import schedule_index, schedule_counts
from shadow_research import EMBARGO, team_features

BOX_METRICS={"NBA":("possessions","off_rating","def_rating"),"NCAAB":("possessions","off_rating","def_rating"),
             "NFL":("yards_per_play","opp_yards_per_play"),"NCAAF":("yards_per_play","opp_yards_per_play"),"NHL":("shots_for",)}
SPORT_METRICS={
    "NBA":("possessions","off_rating","def_rating","availability"),
    "NCAAB":("possessions","off_rating","def_rating","availability"),
    "NFL":("epa_per_play","def_epa_per_play","qb_available","weather_wind"),
    "NCAAF":("epa_per_play","def_epa_per_play","qb_available","talent_rating"),
    "NHL":("xg_for","xg_against","shots_for","goalie_available"),
}
# Deliberately fixed starting priors; tune only on development folds.
HOME_POINTS={"NBA":60,"NCAAB":65,"NFL":45,"NCAAF":60,"NHL":35}
MARGIN_SCALE={"NBA":12,"NCAAB":12,"NFL":7,"NCAAF":14,"NHL":2}


def season(row):
    if pd.notna(row.get("season")):
        try: return str(int(float(row["season"])))
        except (ValueError,TypeError): pass
    d=row["date"]
    # Fall football uses season starting year; basketball/hockey use ending year.
    return str(d.year-int(d.month<8)) if row["sport"] in ("NFL","NCAAF") else str(d.year+int(d.month>=7))


def neutral(row):
    v=row.get("neutral_site")
    if isinstance(v,(bool,np.bool_)): return bool(v)
    if isinstance(v,str) and v.lower() in ("true","false"): return v.lower()=="true"
    return None


def elo_prob(delta): return 1/(1+10**(-float(np.clip(delta,-2000,2000))/400))


class Elo:
    def __init__(self,sport):
        self.sport=sport; self.ratings={}; self.seasons={}
    def rating(self,team,year):
        # Read-only projection: never change season state for a pending event.
        r=self.ratings.get(team,1500.)
        return 1500+.75*(r-1500) if self.seasons.get(team,year)!=year else r
    def probability(self,row):
        yr=season(row); a,b=str(row["home_id"]),str(row["away_id"])
        # Unknown venue gets no home adjustment (explicit missing feature).
        advantage=HOME_POINTS[self.sport] if neutral(row) is False else 0
        return elo_prob(self.rating(a,yr)-self.rating(b,yr)+advantage)
    def update(self,row):
        yr=season(row); a,b=str(row["home_id"]),str(row["away_id"])
        ha,aa=self.rating(a,yr),self.rating(b,yr)
        p=self.probability(row)
        margin=float(row["home_score"])-float(row["away_score"])
        actual=1. if margin>0 else 0. if margin<0 else .5
        mult=min(2.,1+math.log1p(abs(margin)/MARGIN_SCALE[self.sport]))
        delta=20*mult*(actual-p)
        self.ratings[a],self.ratings[b]=ha+delta,aa-delta
        self.seasons[a]=self.seasons[b]=yr


def read_evidence(records):
    """Only explicitly timestamped, pregame-known evidence; never backdate values.

    Record schema: sport,event_id,team_id,start_utc,observed_utc,metrics,source.
    Values must already be sourced as-of that timestamp; unavailable is NaN.
    """
    index=defaultdict(list)
    for r in records:
        if r.get("sport") not in SPORT_METRICS or not r.get("source"): continue
        stamp=pd.to_datetime(r.get("observed_utc"),utc=True,errors="coerce")
        if pd.isna(stamp): continue
        target=pd.to_datetime(r.get("start_utc"),utc=True,errors="coerce")
        if pd.isna(target) or stamp>=target: continue
        index[(r["sport"],str(r.get("event_id")),str(r.get("team_id")))].append((stamp,target,r.get("metrics",{})))
    return index


def evidence_values(index,row,team,cutoff):
    entries=index.get((row["sport"],str(row["event_id"]),team),[])
    target=pd.to_datetime(row.get("date",row.get("start_utc")),utc=True,errors="coerce")
    known=sorted((e for e in entries if e[1]==target and cutoff-pd.Timedelta(hours=24)<=e[0]<=cutoff),key=lambda e:e[0])
    latest={}
    for _,_,m in known: latest.update(m)
    result=[]
    for name in (*SPORT_METRICS[row["sport"]],"reported_out_count","reported_questionable_count"):
        try: v=float(latest[name]); result.append(v if np.isfinite(v) else np.nan)
        except (KeyError,ValueError,TypeError): result.append(np.nan)
    return result


def examples(rows,now,evidence=(),boxes=None,upcoming=()):
    """36 legacy-shape + rating, season/venue, sport score rates and optional evidence."""
    schedule_rows=list(rows)
    rows=sorted((r for r in rows if r["date"]<=now-EMBARGO),key=lambda r:r["date"])
    if not rows: return []
    sport=rows[0]["sport"]; elo=Elo(sport)
    teams=defaultdict(list); adjusted=defaultdict(list); box_history=defaultdict(list); boxes=boxes or {}
    schedules=schedule_index(schedule_rows,upcoming,now) if upcoming else schedule_index(rows); index=read_evidence(evidence)
    cursor=0; output=[]
    # No synthetic result rows. Forecast targets have no outcome and never enter
    # the result queue. For future targets the known-data cutoff is actual as-of.
    targets=[(g,False) for g in rows]+[(g,True) for g in sorted(upcoming,key=lambda g:g["date"]) if g["date"]>now]
    for g,live in targets:
        start=g["date"]; cutoff=min(start-pd.Timedelta(hours=25),now-EMBARGO); yr=season(g)
        while cursor<len(rows) and rows[cursor]["date"]<=cutoff:
            r=rows[cursor]; h,a=str(r["home_id"]),str(r["away_id"])
            p=elo.probability(r)
            for team,pts,allowed,venue,expected in ((h,r["home_score"],r["away_score"],"home",p),
                                                     (a,r["away_score"],r["home_score"],"away",1-p)):
                teams[team].append((r["date"],pts,allowed,"neutral" if neutral(r) is not False else venue,season(r)))
                adjusted[team].append((season(r),float(pts),float(allowed),float(pts-allowed)-MARGIN_SCALE[sport]*(2*expected-1)))
            box=boxes.get((sport,str(r["event_id"])),{})
            for team in (h,a):
                if team in box: box_history[team].append((season(r),box[team]))
            elo.update(r); cursor+=1
        blocks=[]; rates=[]; ext=[]
        for side in ("home","away"):
            team=str(g[side+"_id"]); all_rows=teams[team]
            current=[r for r in all_rows if r[4]==yr]
            if len(all_rows)<3: break
            # Current season aggregates; early-season prior is latest three games.
            used=current if len(current)>=3 else all_rows[-3:]
            f=team_features([r[:4] for r in used],start,side if neutral(g) is False else "neutral")
            f[8],f[10]=schedule_counts(schedules.get(team,[]),start)
            blocks.append(f)
            adj=[r for r in adjusted[team] if r[0]==yr][-10:] or adjusted[team][-3:]
            rates.extend([np.mean([r[1] for r in adj]),np.mean([r[2] for r in adj]),np.mean([r[3] for r in adj]),len(current)])
            ext.extend(evidence_values(index,g,team,min(start-pd.Timedelta(hours=1),now)))
            recent_box=[b for sy,b in box_history[team] if sy==yr][-10:]
            for metric in BOX_METRICS[sport]:
                vals=[b[metric] for b in recent_box if metric in b and np.isfinite(b[metric])]
                ext.append(float(np.mean(vals)) if vals else np.nan)
        if len(blocks)!=2 or (not live and g["home_score"]==g["away_score"]): continue
        h,a=blocks; p=elo.probability(g); venue=neutral(g)
        x=h+a+[u-v for u,v in zip(h,a)]+[elo.rating(str(g["home_id"]),yr)-elo.rating(str(g["away_id"]),yr),
            p,float(venue is True),float(venue is None)]+rates+ext
        output.append(dict(event_id=str(g["event_id"]),date=start,actual=None if live else int(g["home_score"]>g["away_score"]),
                           x=x,elo=p,venue_known=venue is not None,advanced_known=sum(np.isfinite(ext))))
    return output


def lr(x,y):
    if len(y)<40 or len(set(y))<2: return None
    return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True,add_indicator=True),
                         StandardScaler(),LogisticRegression(C=.2,max_iter=1000,random_state=42)).fit(x,y)



def gb(x,y):
    if len(y)<40 or len(set(y))<2: return None
    return make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True,add_indicator=True),
                         GradientBoostingClassifier(n_estimators=60,max_depth=2,min_samples_leaf=8,
                                                    learning_rate=.05,random_state=42)).fit(x,y)

def logit(x):
    x=np.clip(np.asarray(x,dtype=float),1e-6,1-1e-6)
    return np.log(x/(1-x))


def probability_fit(prior,current,keys,minimum=200):
    """Calibrator/stacker fit on earlier out-of-fold rows only."""
    rows=[r for r in prior if all(k in r and np.isfinite(r[k]) for k in keys)]
    y=[r["actual"] for r in rows]
    if len(rows)<minimum or len(set(y))<2: return None
    x=logit([[r[k] for k in keys] for r in rows])
    model=LogisticRegression(C=.1,max_iter=1000,random_state=42).fit(x,y)
    return model.predict_proba(logit([[r[k] for k in keys] for r in current]))[:,1]
