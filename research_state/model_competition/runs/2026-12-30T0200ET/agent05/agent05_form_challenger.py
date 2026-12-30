#!/usr/bin/env python3
"""Agent 05 independent fixed-form challenger. Research only; standard library."""
import argparse
import collections
import hashlib
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

VERSION = "challenger_form_fixed_v1"
CHAMPION = "60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338"
SPORTS = ("NBA", "NFL", "NHL", "NCAAB", "NCAAF")
PRIMARY = {"NBA": "LR", **{s: "RF" for s in SPORTS if s != "NBA"}}
EPS = 1e-7

def digest(data):
    return hashlib.sha256(data).hexdigest()

def number(x):
    return type(x) in (int, float) and math.isfinite(x)

def identity(x):
    return isinstance(x, str) and bool(x.strip())

def stamp(x):
    if not identity(x):
        raise ValueError("invalid timestamp")
    d = datetime.fromisoformat(x.replace("Z", "+00:00"))
    if d.utcoffset() is None:
        raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def event(r):
    if not isinstance(r, dict) or r.get("sport") not in SPORTS or not identity(r.get("event_id")):
        raise ValueError("bad event identity")
    return (r["sport"], r["event_id"], stamp(r.get("start_utc")))

def probability(r):
    """Beta(2,2) smoothing of recorded team win proportions; fixed relative odds.
    No labels, Champion probabilities, odds, fitting, tuning, or future records enter inference."""
    w = []
    for side in ("home", "away"):
        n, p = r.get(side+"_sample"), r.get(side+"_win_pct")
        if not number(n) or n < 3 or int(n) != n or not number(p) or not 0 <= p <= 1:
            raise ValueError("invalid team sample/rate")
        w.append((n*p + 2)/(n+4))
    h, a = w
    return h*(1-a)/(h*(1-a)+a*(1-h))

def index(rows):
    if not isinstance(rows, list):
        raise ValueError("expected list")
    groups, malformed = collections.defaultdict(list), 0
    for row in rows:
        try: groups[event(row)].append(row)
        except (ValueError, TypeError, OverflowError): malformed += 1
    # Quarantine all revisions/duplicates of the same sport/event in each cohort.
    counts = collections.Counter(k[:2] for k, rs in groups.items() for _ in rs)
    accepted = {k: rs[0] for k, rs in groups.items() if counts[k[:2]] == 1}
    return accepted, malformed + sum(len(rs) for k, rs in groups.items() if k not in accepted)

def archived_pred(r, floor, locked=False):
    k = event(r)
    start, pred = k[2], stamp(r.get("prediction_utc"))
    if r.get("model_sha256") != CHAMPION or r.get("model_version") != "v1.6_raw" or r.get("model") != PRIMARY[k[0]] or r.get("status") != "RESEARCH_FORECAST" or r.get("mode") != "TRACK_ONLY":
        raise ValueError("model identity")
    if not floor < pred < start or not all(identity(r.get(key)) for key in ("home", "away")) or r["home"] == r["away"]:
        raise ValueError("pregame timestamp/identity")
    p, q = r.get("raw_home_probability"), r.get("raw_away_probability")
    if not all(number(x) and 0 <= x <= 1 for x in (p,q)) or abs(p+q-1)>1e-10:
        raise ValueError("invalid Champion forecast")
    if locked:
        obs, cut = stamp(r.get("observed_utc")), stamp(r.get("cutoff_utc"))
        if cut != start-timedelta(hours=1) or not start-timedelta(hours=4) <= obs <= cut or pred > obs:
            raise ValueError("outside observed lock window")
    return probability(r)

def final_label(r, original, g):
    if r.get("result") not in ("CORRECT","INCORRECT") or g is None or original is None or g.get("state") != "post" or g.get("source") != "ESPN final scoreboard" or original.get("final_identity_verified") is not True:
        raise ValueError("unverified final")
    if any(not identity(r.get(k)) or r[k]!=g.get(k) or r[k]!=original.get(k) for k in ("home","away")):
        raise ValueError("team names mismatch")
    for side in ("home","away"):
        fid = g.get(side+"_id")
        if not identity(fid) or fid!=original.get("final_"+side+"_id"):
            raise ValueError("team IDs mismatch")
        if r.get(side+"_id") is not None and r[side+"_id"]!=fid:
            raise ValueError("captured team ID mismatch")
    if g["home_id"]==g["away_id"] or stamp(original.get("final_start_utc"))!=event(g)[2]:
        raise ValueError("final start/IDs mismatch")
    scores = [g.get(side+"_score") for side in ("home","away")]
    if not all(number(v) and v>=0 for v in scores) or scores[0]==scores[1]:
        raise ValueError("invalid or tied score")
    for record in (r,original):
        reported = [record.get("final_"+s+"_score") for s in ("home","away")]
        if not all(number(v) for v in reported) or reported!=scores:
            raise ValueError("score mismatch")
    y=int(scores[0]>scores[1])
    winner=r["home"] if y else r["away"]
    if r.get("actual_winner")!=winner or (r["result"]=="CORRECT")!=(r.get("predicted_winner")==winner):
        raise ValueError("grade mismatch")
    return y

def metrics(records, name):
    if not records:
        return {"n":0,"accuracy":None,"log_loss":None,"brier":None,"ece_10":None,"ties":0}
    p=[r[name] for r in records]; y=[r["y"] for r in records]
    n=len(y)
    bins=collections.defaultdict(list)
    for a,b in zip(p,y):
        bins[min(9,int(a*10))].append((a,b))
    return {"n":n,"accuracy":sum(.5 if a==.5 else float((a>.5)==bool(b)) for a,b in zip(p,y))/n,
            "log_loss":sum(-math.log(max(EPS,min(1-EPS,a if b else 1-a))) for a,b in zip(p,y))/n,
            "brier":sum((a-b)**2 for a,b in zip(p,y))/n,
            "ece_10":sum(abs(sum(a-b for a,b in vals)) for vals in bins.values())/n,
            "ties":p.count(.5)}

def compare(records):
    return {"challenger":metrics(records,"challenger"),"champion":metrics(records,"champion"),
            "utc_days":len({r["day"] for r in records})}

def evaluate(src, finals):
    if (src.get("model_version"),src.get("model_sha256"),src.get("mode")) != ("v1.6_raw",CHAMPION,"TRACK_ONLY"):
        raise ValueError("unexpected archive identity")
    floor=stamp(src.get("model_source_latest_utc"))+timedelta(hours=24)
    generated=stamp(src.get("generated_utc"))
    final_generated=stamp(finals.get("generated_utc"))
    orig, orig_bad=index(src.get("results"))
    fi, fi_bad=index(finals.get("games"))
    groups={}
    for label, locked in (("original",False),("locked",True)):
        rows, bad=(index(src.get("locked_results")) if locked else (orig,orig_bad))
        rejected=collections.Counter({"duplicate_or_invalid_identity":bad})
        records=[]
        for k,r in sorted(rows.items(),key=lambda t:(t[0][2],t[0][:2])):
            try:
                p=archived_pred(r,floor,locked)
                if k[2]>=min(generated,final_generated): raise ValueError("event not historical at export")
                y=final_label(r,orig.get(k),fi.get(k))
            except (ValueError,TypeError,OverflowError) as exc:
                rejected[str(exc)]+=1
                continue
            records.append({"sport":k[0],"day":k[2].date().isoformat(),"champion":r["raw_home_probability"],"challenger":p,"y":y})
        days=sorted({r["day"] for r in records})
        groups[label]={"source_rows":len(rows)+bad,"excluded":dict(rejected),
                       "overall":compare(records),"by_sport":{s:compare([r for r in records if r["sport"]==s]) for s in SPORTS},
                       "daily":{d:compare([r for r in records if r["day"]==d]) for d in days}}
    # Prospective inference on the captured archive, not a live feed or confirmed lock.
    upcoming, bad=index(src.get("predictions"))
    forecasts=collections.Counter(); rejected=collections.Counter({"duplicate_or_invalid_identity":bad})
    for k,r in upcoming.items():
        try:
            if k[2]<=generated: raise ValueError("not upcoming at snapshot")
            archived_pred(r,floor)
            if stamp(r.get("prediction_utc"))>generated: raise ValueError("future prediction timestamp")
        except (ValueError,TypeError,OverflowError) as exc:
            rejected[str(exc)]+=1
        else: forecasts[k[0]]+=1
    return {"cohorts":groups,"final_duplicate_or_invalid_rows":fi_bad,
            "snapshot_inference":{"eligible_count":sum(forecasts.values()),"by_sport":dict(forecasts),"excluded":dict(rejected),"generated_utc":src["generated_utc"]}}

def load(path, sha=None):
    raw=Path(path).read_bytes()
    actual=digest(raw)
    if sha is not None and actual!=sha:
        raise ValueError("input SHA-256 mismatch")
    return json.loads(raw),actual

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcomes",type=Path)
    parser.add_argument("finals",type=Path)
    parser.add_argument("--outcomes-sha256",required=True)
    parser.add_argument("--finals-sha256",required=True)
    parser.add_argument("--model-sha256",required=True)
    a=parser.parse_args()
    try:
        model_sha=digest(Path(__file__).read_bytes())
        if model_sha!=a.model_sha256: raise ValueError("model SHA-256 mismatch")
        src,s1=load(a.outcomes,a.outcomes_sha256)
        fi,s2=load(a.finals,a.finals_sha256)
        report=evaluate(src,fi)
        status="EXECUTED_DIAGNOSTIC" if any(c["overall"]["challenger"]["n"] for c in report["cohorts"].values()) else "BLOCKED_NO_MATCHED_DIAGNOSTIC_GAMES"
        print(json.dumps({"version":VERSION,"model_sha256":model_sha,"training_status":"NOT_APPLICABLE_FIXED_FORM",
            "training_cutoff_utc":None,"official_frozen_model":"adaptive_v4_shadow_1","official_frozen_status":"NOT_EVALUATED",
            "source_sha256":{"outcomes":s1,"finals":s2},"status":status,"mode":"TRACK_ONLY_RESEARCH",
            "strict_competition_games":0,"strict_score":None,"roi":None,"drawdown":None,"promotion_eligible":False,
            "point_in_time_lineage_certified":False,"network_calls":0,"report":report},indent=2,allow_nan=False))
        return 0 if status=="EXECUTED_DIAGNOSTIC" else 2
    except (OSError,ValueError,TypeError,AttributeError,KeyError,OverflowError) as exc:
        print(json.dumps({"version":VERSION,"status":"BLOCKED_INPUT","error":str(exc),"strict_score":None,"promotion_eligible":False}))
        return 2

if __name__=="__main__":
    sys.exit(main())
