#!/usr/bin/env python3
"""Read-only analysis of frozen Champion replay. No network, no model fitting.
Usage: python agent06/error_diagnostic.py agent06/champion_replay_actual.json competition/outcome_predictions.json
"""
import argparse, hashlib, json, math, random, statistics
from collections import defaultdict
from pathlib import Path

EXPECTED_SOURCE="e130b48f5b0ea60dfd2fb49c64dd9a6967a08d6c152dc2ec42efac18df5561b7"
EXPECTED_MODEL="60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338"
SPORTS=["NBA","NFL","NHL","NCAAB","NCAAF"]
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def probs(r):
    p=r["p"]; y=r["y"]
    if not (isinstance(p,(int,float)) and 0<=p<=1 and y in (0,1)): raise ValueError("Invalid replay row")
    q=min(1-1e-7,max(1e-7,p))
    conf=max(p,1-p)
    hit=.5 if p==.5 else int((p>.5)==bool(y))
    loss=-(y*math.log(q)+(1-y)*math.log1p(-q))
    return conf,hit,loss,(p-y)**2
def stat(rs):
    if not rs:return None
    vals=[probs(r) for r in rs]
    n=len(rs); h=sum(x[1] for x in vals); day=set(r["day"] for r in rs)
    return dict(n=n,days=len(day),correct=h,incorrect=n-h,accuracy=h/n,confidence=statistics.mean(x[0] for x in vals),calibration_gap=statistics.mean(x[0]-x[1] for x in vals),log_loss=statistics.mean(x[2] for x in vals),brier=statistics.mean(x[3] for x in vals),home_win_rate=statistics.mean(r["y"] for r in rs),home_pick_rate=statistics.mean(float(r["p"]>.5) for r in rs))
def pct(xs,q):
    xs=sorted(xs);n=(len(xs)-1)*q;l=math.floor(n);u=math.ceil(n)
    return xs[l]+(xs[u]-xs[l])*(n-l)
def ci_vs_coin(rs):
    # Same events, fixed no-fitted baseline forecast 0.5, not a betting comparison.
    grouped=defaultdict(list)
    for r in rs: grouped[r["day"]].append(probs(r))
    days=list(sorted(grouped))
    if len(days)<2:return None
    g=[(len(grouped[d]),sum(x[2]-math.log(2) for x in grouped[d]),sum(x[3]-.25 for x in grouped[d])) for d in days]
    rng=random.Random(20261224)
    samples=[[],[]]
    for _ in range(10000):
        picks=rng.choices(g,k=len(g));n=sum(x[0] for x in picks)
        for i in (1,2):samples[i-1].append(sum(x[i] for x in picks)/n)
    return {k:[pct(v,.025),pct(v,.975)] for k,v in zip(("log_loss_model_minus_coin","brier_model_minus_coin"),samples)}
def cohort(rs):
    total=stat(rs)
    agg={"metrics":total,"vs_fixed_no_skill_coin_ci95":ci_vs_coin(rs),"by_sport":{},"by_confidence":{}}
    intervals=[(.50,.60),(.60,.70),(.70,.80),(.80,.90),(.90,1.000001)]
    for s in SPORTS:
        sub=[r for r in rs if r["sport"]==s]
        agg["by_sport"][s]={"metrics":stat(sub),"coin_ci95":ci_vs_coin(sub),"high_confidence_70_plus":stat([r for r in sub if probs(r)[0]>=.7]),"near_coin_lt_60":stat([r for r in sub if probs(r)[0]<.6])}
    for a,b in intervals:
        agg["by_confidence"][f"{a:.2f}-{min(b,1):.2f}"]=stat([r for r in rs if a<=probs(r)[0]<b])
    return agg
def paired(original,locked):
    def key(r):return (r["sport"],r["event_id"],r["start_utc"])
    a={key(r):r for r in original};b={key(r):r for r in locked}
    if len(a)!=len(original) or len(b)!=len(locked):raise ValueError("Duplicate replay identities")
    keys=sorted(a.keys()&b.keys())
    if any(a[k]["y"]!=b[k]["y"] for k in keys):raise ValueError("Final conflict")
    def describe(ks):
        changes=[(probs(a[k]),probs(b[k]),a[k]["day"]) for k in ks]
        if not changes:return None
        n=len(changes);orig=sum(c[0][1] for c in changes);new=sum(c[1][1] for c in changes)
        improved=sum(c[0][1]<c[1][1] for c in changes);worse=sum(c[0][1]>c[1][1] for c in changes)
        d=defaultdict(list)
        for old,current,day in changes:d[day].append([current[i]-old[i] for i in (1,2,3)])
        groups=[(len(d[k]),*[sum(row[i] for row in d[k]) for i in range(3)]) for k in sorted(d)]
        conf=None
        if len(groups)>1:
            rng=random.Random(20261224); vals=[[],[],[]]
            for _ in range(10000):
                g=rng.choices(groups,k=len(groups));total=sum(v[0] for v in g)
                for i in range(3):vals[i].append(sum(v[i+1] for v in g)/total)
            conf={k:[pct(v,.025),pct(v,.975)] for k,v in zip(("accuracy_delta","log_loss_delta","brier_delta"),vals)}
        m=improved+worse
        pval=min(1.0,2*sum(math.comb(m,j)/2**m for j in range(min(improved,worse)+1))) if m else 1.0
        return {"n":n,"days":len(groups),"original_correct":orig,"locked_correct":new,"improved":improved,"worse":worse,"accuracy_delta":(new-orig)/n,"log_loss_delta":statistics.mean(c[1][2]-c[0][2] for c in changes),"brier_delta":statistics.mean(c[1][3]-c[0][3] for c in changes),"day_block_ci95":conf,"mcnemar_exact_p_illustrative":pval}
    return {"all":describe(keys),"by_sport":{s:describe([k for k in keys if k[0]==s]) for s in SPORTS},"note":"Same event/fixed Champion original vs locked observed capture. Not two model variants; results diagnostic only. Ordered timestamp confirmations are distinct from publication-verified locks; strict verified competition count is zero."}
def published(rows):
    groups=defaultdict(list)
    for r in rows:
        if r.get("result") in ("CORRECT","INCORRECT"):
            for s in ("all",r["sport"]):groups[s].append(r)
    return {k:{"n":len(v),"correct":sum(r["result"]=="CORRECT" for r in v),"accuracy":sum(r["result"]=="CORRECT" for r in v)/len(v)} for k,v in groups.items()}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("replay");p.add_argument("source");a=p.parse_args()
    if sha(a.source)!=EXPECTED_SOURCE: raise SystemExit("Wrong source bytes; do not evaluate.")
    raw=json.loads(Path(a.source).read_text());replay=json.loads(Path(a.replay).read_text())
    if replay["source_hashes"][:2]!=[EXPECTED_MODEL,EXPECTED_SOURCE] or replay["version"]!="v1.6_raw": raise SystemExit("Wrong replay identity")
    for v in replay["replay"].values():
        if v["replayed"]!=v["matching_probability_1e_10"] or v["mismatch"]:raise SystemExit("Replay not verified")
    out={"source_sha":sha(a.source),"replay_sha":sha(a.replay),"model_sha":EXPECTED_MODEL,"published_original":published(raw["results"]),"published_locked":published(raw["locked_results"]),"diagnostic_original":cohort(replay["cohorts"]["original"]["records"]),"diagnostic_locked":cohort(replay["cohorts"]["locked"]["records"]),"same_event_original_vs_locked":paired(replay["cohorts"]["original"]["records"],replay["cohorts"]["locked"]["records"]),"strict_timely_locked":replay["cohorts"]["locked"]["timely_lock_confirmation_count"],"strict_timely_locked_legacy_field_note":"Historical field name: counts ordered confirmation timestamps only, not publication or full-protocol eligibility.","ordered_time_valid_lock_count":replay["cohorts"]["locked"]["timely_lock_confirmation_count"],"strict_verified_competition_count":replay["cohorts"]["locked"]["verified_strict_competition_count"],"classification":"DIAGNOSTIC_ONLY; no proven out-of-sample provenance, no market prices, no paired Challenger, no certified ROI"}
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__": main()
