#!/usr/bin/env python3
"""Separate, no-fit matchup diagnostic. No production writes, odds, or training.
Historical final-start proxy; assumes 24h before the archived forecast is conservative.
Not point-in-time receipt proof, not evidence for promotion. Fixed research weights;
do not choose or tune them using these results.
"""
import argparse, hashlib, json, math, unittest
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

SPORTS = ("NBA", "NHL")
EMBARGO = timedelta(hours=24)

def dt(s):
    if not s: return None
    try:
        t = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return t if t.tzinfo is not None else None
    except (ValueError, TypeError, AttributeError): return None

def ids(r):
    return tuple(str(r.get(k) or "") for k in ("home_id","away_id"))

def key(r):
    return str(r.get("sport")),str(r.get("event_id"))

def final_winner(r):
    a,b = r.get("home_score"),r.get("away_score")
    if not isinstance(a,(int,float)) or not isinstance(b,(int,float)) or a==b or not all(math.isfinite(v) and v>=0 for v in (a,b)): return None
    return ids(r)[0 if a>b else 1]

def features(history, sport, home, away, observed):
    """Historical finals only; exact same-league team IDs, prior start + embargo."""
    prev=[g for g in history if g["sport"]==sport and dt(g["start_utc"])<=observed-EMBARGO]
    def recent(team):
        games=[g for g in prev if team in ids(g)][-5:]
        if len(games)<3:return None,len(games)
        return (sum(final_winner(g)==team for g in games)+2)/(len(games)+4),len(games)
    hr,hn=recent(home); ar,an=recent(away)
    h2h=[g for g in prev if set(ids(g))=={home,away}][-5:]
    h2hp=(sum(final_winner(g)==home for g in h2h)+2)/(len(h2h)+4) if h2h else None
    formp=.5+.5*(hr-ar) if hr is not None and ar is not None else None
    return formp,h2hp,hn,an,len(h2h)

def variants(p,form,h2h):
    return {"champion":p, "form20":.8*p+.2*form if form is not None else p,
            "h2h10":.9*p+.1*h2h if h2h is not None else p,
            "both":(1-(.2 if form is not None else 0)-(.1 if h2h is not None else 0))*p+
                  (.2*form if form is not None else 0)+(.1*h2h if h2h is not None else 0)}

def metric(rows, method):
    n=len(rows)
    if not n:return {"n":0}
    ps=[(r["p"][method],r["y"]) for r in rows]
    return {"n":n,"correct":sum((p>.5 and y==1) or (p<.5 and y==0) for p,y in ps),
            "ties":sum(p==.5 for p,y in ps),
            "accuracy":sum((p>.5 and y==1) or (p<.5 and y==0) for p,y in ps)/n,
            "brier":sum((p-y)**2 for p,y in ps)/n,
            "log_loss":sum(-math.log(max(1e-15,p if y else 1-p)) for p,y in ps)/n}

def audit(o,h):
    rejects=Counter(); histories={}; conflict=set()
    for g in h["games"]:
        if g.get("sport") not in SPORTS or not dt(g.get("start_utc")) or not all(ids(g)) or ids(g)[0]==ids(g)[1] or g.get("state")!="post" or not final_winner(g):continue
        k=key(g)
        if k in histories and (ids(histories[k]),histories[k]["start_utc"],final_winner(histories[k]))!=(ids(g),g["start_utc"],final_winner(g)):conflict.add(k)
        histories[k]=g
    history=sorted((v for k,v in histories.items() if k not in conflict),key=lambda g:dt(g["start_utc"]))
    finals={key(g):g for g in history}; rows=[]; used=set()
    for r in o["locked_results"]:
        if r.get("sport") not in SPORTS: continue
        k=key(r); g=finals.get(k); obs=dt(r.get("observed_utc")); start=dt(r.get("start_utc")); pred=dt(r.get("prediction_utc")); cut=dt(r.get("effective_cutoff_utc") or r.get("cutoff_utc"))
        if not g or not start or dt(g["start_utc"])!=start or not all(ids(r)) or ids(g)!=ids(r):
            rejects["missing_or_mismatched_final"]+=1;continue
        if not (r.get("locked") and r.get("precutoff_observation_verified") and pred and obs and cut and pred<=obs<=cut<=start-timedelta(hours=1)):
            rejects["unverified_observation_or_cutoff"]+=1;continue
        if k in used:rejects["duplicate"]+=1;continue
        p=r.get("raw_home_probability")
        if not isinstance(p,(int,float)) or not math.isfinite(p) or not 0<=p<=1 or r.get("model_version")!="v1.6_raw" or r.get("result") not in ("CORRECT","INCORRECT"):
            rejects["invalid_model_or_grade"]+=1;continue
        home,away=ids(r); y=int(final_winner(g)==home)
        if r.get("actual_winner") != g["home" if y else "away"] or r.get("final_home_score")!=g["home_score"] or r.get("final_away_score")!=g["away_score"]:
            rejects["grade_conflict"]+=1;continue
        f,t,hn,an,nn=features(history,r["sport"],home,away,obs)
        used.add(k); rows.append({"sport":r["sport"],"event_id":k[1],"start_utc":r["start_utc"],"y":y,"recent_n":[hn,an],"h2h_n":nn,"p":variants(p,f,t),"form_available":f is not None,"h2h_available":t is not None})
    summary={}
    for sport in SPORTS:
        sr=[r for r in rows if r["sport"]==sport]
        summary[sport]={}
        for label,sub in [("all",sr),("recent_form_available",[r for r in sr if r["form_available"]]),("h2h_available",[r for r in sr if r["h2h_available"]])]:
            summary[sport][label]={m:metric(sub,m) for m in ("champion","form20","h2h10","both")}
    return {"scope":"NO_FIT_RETROSPECTIVE_FINAL_START_PROXY","warning":"Not strict point-in-time publication proof; 24-hour start embargo only. Limited archive coverage; no tuning, no promotion.","fixed_weights":{"recent_form":.2,"head_to_head":.1},"source_finals":len(history),"excluded_conflicting_events":len(conflict),"rejected":dict(rejects),"sports":summary,"rows":rows}

class Tests(unittest.TestCase):
    def test_no_future_leak(self):
        g={"sport":"NBA","home_id":"A","away_id":"B","home_score":99,"away_score":90,"start_utc":"2026-12-27T12:00:00Z"}
        self.assertEqual(features([g],"NBA","A","B",dt("2026-12-28T11:00:00Z"))[4],0)
        self.assertEqual(features([g],"NBA","A","B",dt("2026-12-28T12:00:00Z"))[4],1)
    def test_h2h_orientation(self):
        g={"sport":"NBA","home_id":"B","away_id":"A","home_score":90,"away_score":99,"start_utc":"2026-12-25T12:00:00Z"}
        self.assertEqual(features([g],"NBA","A","B",dt("2026-12-28T12:00:00Z"))[1],.6)
    def test_missing_no_change(self):
        self.assertEqual(set(variants(.63,None,None).values()),{.63})
    def test_other_sport_no_h2h(self):
        g={"sport":"NHL","home_id":"A","away_id":"B","home_score":3,"away_score":0,"start_utc":"2026-12-25T12:00:00Z"}
        self.assertEqual(features([g],"NBA","A","B",dt("2026-12-28T12:00:00Z"))[4],0)
    def test_normalized_blend(self):
        self.assertAlmostEqual(variants(.6,.7,.8)["both"],.64)
    def test_recent_minimum(self):
        g={"sport":"NBA","home_id":"A","away_id":"B","home_score":90,"away_score":99,"start_utc":"2026-12-25T12:00:00Z"}
        self.assertIsNone(features([g],"NBA","A","B",dt("2026-12-28T12:00:00Z"))[0])
    def test_metric(self):
        v=metric([{"p":{"x":.8},"y":1},{"p":{"x":.2},"y":0}],"x")
        self.assertEqual(v["correct"],2);self.assertAlmostEqual(v["brier"],.04)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outcomes",type=Path);p.add_argument("--history",type=Path);p.add_argument("--output",type=Path);p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
        raise SystemExit(not r.wasSuccessful())
    if not all((a.outcomes,a.history,a.output)):p.error("provide --outcomes, --history, --output")
    o,h=a.outcomes.read_bytes(),a.history.read_bytes()
    result=audit(json.loads(o),json.loads(h));result["input_sha256"]={"outcomes":hashlib.sha256(o).hexdigest(),"history":hashlib.sha256(h).hexdigest()}
    result["source_generated_utc"]={"outcomes":json.loads(o).get("generated_utc"),"history":json.loads(h).get("generated_utc")}
    a.output.write_text(json.dumps(result,indent=2)+"\n");print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
if __name__=="__main__":main()
