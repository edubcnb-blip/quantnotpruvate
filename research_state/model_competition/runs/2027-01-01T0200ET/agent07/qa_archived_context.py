#!/usr/bin/env python3
"""Independent stdlib audit of immutable feedback archives; does NOT fit or touch production.
Reads local pins and independently assembles first eligible forecast and earliest final availability.
"""
import argparse, gzip, hashlib, json, math, re
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
PRIOR_SHA = "94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0"
SHA = re.compile(r"^[0-9a-f]{64}$")
OUTCOME_SPORTS=("NBA","NFL","NHL","NCAAB","NCAAF")
MODEL = "60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338"
def date(s): 
    d=datetime.fromisoformat(s.replace("Z","+00:00"))
    assert d.tzinfo is not None
    return d.astimezone(timezone.utc)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def gitblob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def key(r):
    sport,event,home,away=(str(r[k]) for k in ("sport","event_id","home_id","away_id"))
    if any(x in ("","None") for x in (sport,event,home,away)) or home==away:raise ValueError("invalid official key")
    return sport,event,home,away,date(r["start_utc"])
def finite_probs(r):
    a,b=float(r["raw_home_probability"]),float(r["raw_away_probability"])
    if not (math.isfinite(a) and math.isfinite(b) and 0<=a<=1 and 0<=b<=1 and abs(a+b-1)<=1e-6):raise ValueError("invalid probability")
    return a
def main(n):
    raw=n.manifest.read_bytes(); assert digest(raw)==n.manifest_sha256
    manifest=json.loads(raw)
    seed_raw=n.seed.read_bytes();assert digest(seed_raw)==PRIOR_SHA
    seed=json.loads(seed_raw); assert len(seed)==166 and manifest[:166]==seed and len(manifest)==n.expected_count
    paths=set(); pairs=[]
    for e in manifest:
        pub,marker,commit,path=e["verification_log"].split(); assert marker=="VERIFIED_DURABLE_RESEARCH_RECEIPT" and path not in paths
        published=date(pub); assert published<=date(n.as_of)
        paths.add(path); receipt_raw=(n.cache/commit/path).read_bytes(); gz=(n.cache/commit/(path+".gz")).read_bytes()
        assert gitblob(receipt_raw)==e["receipt_blob_sha"] and gitblob(gz)==e["snapshot_blob_sha"]
        receipt=json.loads(receipt_raw); snapshot=json.loads(gzip.decompress(gz))
        assert digest(gz)==receipt["snapshot_sha256"] and receipt["snapshot_path"]==path+".gz"
        assert path.rsplit("/",1)[1]==str(receipt["run_id"])+"."+str(receipt["attempt"])+".json"
        assert receipt["scope"]=="PUBLIC_RESEARCH_ONLY" and receipt["mode"]=="TRACK_ONLY" and receipt["status"]=="RECORDED"
        captured=date(receipt["captured_utc"]); assert captured<=published
        pairs.append((published,path,captured,receipt["sources"],snapshot))
    forecasts={}; finals={}; disputed=set(); counts=Counter(); contexts={}
    adv={
      "NBA": ("possessions","off_rating","def_rating","efg_pct","turnover_pct","off_rebound_pct","free_throw_rate","starting_lineup","availability"),
      "NHL": ("xg_for","xg_against","shots_for","starting_goalie","goalie_available","gsax","power_play_pct","penalty_kill_pct"),
      "NFL": ("epa_per_play","def_epa_per_play","success_rate","qb_available","qb_efficiency","pressure_rate","turnover_rate","weather_wind","special_teams_rating"),
      "NCAAF": ("epa_per_play","def_epa_per_play","success_rate","strength_of_schedule","conference_strength","qb_available","talent_rating","bowl_opt_outs","transfer_availability"),
      "NCAAB": ("possessions","off_rating","def_rating","efg_pct","turnover_pct","off_rebound_pct","free_throw_rate","strength_of_schedule","opponent_rating","availability","starting_lineup")}
    def finite(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
    for pub,path,cap,sources,snap in sorted(pairs,key=lambda x:x[0]):
        counts["verified_pairs"]+=1
        eligible_source=lambda section:sources[section]["status"]=="FRESH" and SHA.fullmatch(sources[section]["source_sha256"]) is not None and date(sources[section]["source_timestamp"])<=cap<=pub
        cx={}
        if eligible_source("expanded"):
            for g in snap["expanded"]["games"]:
                try:
                    k=key(dict(g,start_utc=g["date"]))
                    c=g["scoreboard_context"]
                    if key(c)!=k or c["state"]!="pre" or not date(c["observed_utc"])<=cap<=pub:continue
                    h,a=g["home_stats"],g["away_stats"]
                    cx[k]={"recent_form":all(finite(z.get(f)) for z in (h,a) for f in ("last_5_win_pct","last_10_win_pct")),
                       "rest":all(finite(z.get("hours_since_last_start")) for z in (h,a)),
                       "venue_splits":finite(h.get("home_win_pct")) and finite(a.get("away_win_pct")),
                       "explicit_advanced_keys_present":[f for f in adv[k[0]] if any(z.get(f) is not None for z in (h,a))]}
                except (KeyError,TypeError,ValueError):continue
        if eligible_source("outcomes"):
            for row in snap["outcomes"]["predictions"]:
                try:
                    k=key(row); p=finite_probs(row); predicted,observed,cutoff=(date(row[x]) for x in ("prediction_utc","observed_utc","cutoff_utc")); start=k[-1]
                    if not (row["status"]=="RESEARCH_FORECAST" and row["mode"]=="TRACK_ONLY" and row["model_version"]=="v1.6_raw" and SHA.fullmatch(row["model_sha256"])
                        and start-timedelta(hours=4)<=predicted<=observed<=pub<=cutoff<=start-timedelta(hours=1)):
                        counts["forecast_rejected"]+=1; continue
                    fk=(*k,row["model_sha256"])
                    if fk not in forecasts:contexts[fk]=cx.get(k)
                    forecasts.setdefault(fk,dict(pub=pub,p=p,cutoff=cutoff,path=path,predicted=predicted,observed=observed))
                except (KeyError,ValueError,TypeError): counts["forecast_invalid"]+=1
        if eligible_source("history"):
            for row in snap["history"]["games"]:
                try:
                    k=key(row); h,a=(float(row[k]) for k in ("home_score","away_score"))
                    if not(row["state"]=="post" and row["source"]=="ESPN final scoreboard" and k[-1]<pub and math.isfinite(h) and math.isfinite(a) and min(h,a)>=0 and h!=a and h%1==a%1==0):
                        counts["label_rejected"]+=1; continue
                    if k in finals and finals[k]["score"]!=(h,a): disputed.add(k)
                    finals.setdefault(k,dict(pub=pub,score=(h,a),label=int(h>a),path=path))
                except (KeyError,ValueError,TypeError):counts["label_invalid"]+=1
    counts["eligible_forecasts"]=len(forecasts)
    groups=defaultdict(list); ids=Counter()
    for k,fore in forecasts.items():
        identity,model=k[:-1],k[-1]
        if identity in disputed:counts["conflicting_final"]+=1;continue
        if identity not in finals:counts["pending_final"]+=1;continue
        record=finals[identity]
        if fore["pub"]<record["pub"]:
            groups[(identity[0],model)].append((identity,fore,record)); ids[(identity[0],identity[1],model)]+=1
    counts["matched_labels"]=sum(map(len,groups.values()))
    reference=json.loads(n.reference.read_bytes())
    assert counts==reference["counts"],(counts,reference["counts"])
    assert len([k for k,v in ids.items() if v>1])==0,"Multiple revision keys for same official event"
    assert all(m==MODEL for _,m in groups)
    coverage={}; summary={}; as_of=date(n.as_of); embargo=timedelta(hours=24)
    for sp in OUTCOME_SPORTS:
        rows=groups[(sp,MODEL)]
        covers=[contexts[(*x[0],MODEL)] for x in rows]
        coverage[sp]={"labeled":len(rows),"context_exact_match":sum(c is not None for c in covers),
            "complete_recent_form":sum(c["recent_form"] for c in covers if c is not None),
            "complete_rest":sum(c["rest"] for c in covers if c is not None),
            "complete_venue":sum(c["venue_splits"] for c in covers if c is not None),
            "advanced_explicit_field_count":sum(len(c["explicit_advanced_keys_present"]) for c in covers if c is not None)}
        ready=[x for x in rows if x[2]["pub"]<=as_of-embargo]
        cls=Counter(r[2]["label"] for r in ready)
        potential=[]
        for x in rows:
            train=[y for y in rows if y[0][1]!=x[0][1] and y[2]["pub"]<=x[1]["pub"]-embargo]
            hist=Counter(y[2]["label"] for y in train)
            if len(train)>=200 and min(hist[0],hist[1])>=30:potential.append(x)
        assert len(ready)<200 and len(potential)==0
        assert all(x[1]["pub"]<=x[0][-1]-timedelta(hours=1)<x[2]["pub"] for x in rows)
        summary[sp]=dict(matched=len(rows),embargo_ready=len(ready),class_0=cls[0],class_1=cls[1],eligible_walkforward_scored=len(potential),
            max_historical_training_count=max((sum(y[0][1]!=x[0][1] and y[2]["pub"]<=x[1]["pub"]-embargo for y in rows) for x in rows),default=0),
            min_published_lead_minutes=min(((x[0][-1]-x[1]["pub"]).total_seconds()/60 for x in rows),default=None),
            published_before_exact_T1h_count=sum(x[1]["cutoff"]==x[0][-1]-timedelta(hours=1) for x in rows),
            fit_eligible=False)
        ref=next((r for r in reference["models"] if r["sport"]==sp),None)
        if not rows:assert ref is None
        else:
            assert ref["matched"]==len(rows) and ref["training_count"]==len(ready) and {str(k):v for k,v in cls.items()}==ref["training_classes"] and ref["coefficients"] is None and ref["paired_raw"] is None and ref["paired_calibrated"] is None
    result=dict(verified_manifest_sha256=digest(raw),seed_166_entries_unchanged=True,unique_receipt_paths=len(paths),manifest_archive_pairs_verified=len(pairs),as_of=as_of.isoformat(),model_sha256=MODEL,counts=dict(counts),duplicate_official_events_by_model=0,counts_match_reference=True,feedback_research_only=True,by_sport=summary,archived_context_coverage=coverage,fit_performed=False,strict_competition_score=None,promotion_eligible=False)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for a in ("manifest","seed","cache","reference"):p.add_argument(a,type=Path)
    p.add_argument("--as-of",required=True);p.add_argument("--manifest-sha256",required=True);p.add_argument("--expected-count",required=True,type=int)
    main(p.parse_args())
