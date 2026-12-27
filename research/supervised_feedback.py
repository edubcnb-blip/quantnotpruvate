"""OmniQuant supervised feedback v1: offline, public-research-only calibration.

Input: JSON array of {"job_id": int, "verification_log": exact GitHub Actions
success line, "receipt_blob_sha": str, "snapshot_blob_sha": str}. The caller
must retrieve logs and blob IDs from GitHub; never synthesize proof.
Each successful readback line pins the receipt and gzip to an immutable commit.
No model, ledger, or production file is modified.
"""
import argparse
import gzip
import hashlib
import json
import math
import re
import unittest
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

VERSION = "supervised_feedback_v1"
BASE = "https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/"
MIN_TRAIN, MIN_CLASS, EMBARGO_HOURS = 200, 30, 24
MARKER = re.compile(r"^(\S+) VERIFIED_DURABLE_RESEARCH_RECEIPT ([0-9a-f]{40}) (research_state/backend_runs/\d{4}-\d\d-\d\d/\d+\.\d+\.json)$")
SHA = re.compile(r"^[0-9a-f]{64}$")
BLOB = re.compile(r"^[0-9a-f]{40}$")

def dt(s):
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("naive datetime")
    return t.astimezone(timezone.utc)

def identity(r):
    k = tuple(str(r[x]) for x in ("sport", "event_id", "home_id", "away_id"))
    if any(not v or v == "None" for v in k) or k[2] == k[3]:
        raise ValueError("bad identity")
    return (*k, dt(r["start_utc"]))

def blob_sha(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

def read_pair(entry, cache=None):
    match = MARKER.fullmatch(entry["verification_log"].strip())
    if not match or not isinstance(entry["job_id"], int) or entry["job_id"] <= 0:
        raise ValueError("missing exact successful readback")
    published, commit, path = match.groups()
    published = dt(published)
    def get(p, expected):
        if not BLOB.fullmatch(expected):
            raise ValueError("missing pinned blob SHA")
        local = Path(cache) / commit / p if cache else None
        if local and local.exists():
            data = local.read_bytes()
        else:
            with urllib.request.urlopen(BASE + commit + "/" + p, timeout=25) as res:
                data = res.read()
            if local:
                local.parent.mkdir(parents=True, exist_ok=True)
                local.write_bytes(data)
        if blob_sha(data) != expected:
            raise ValueError("Git blob mismatch: " + p)
        return data
    receipt = json.loads(get(path, entry["receipt_blob_sha"]))
    compressed = get(path+".gz", entry["snapshot_blob_sha"])
    if (receipt["snapshot_path"] != path+".gz"
        or path.split("/")[-1] != f'{receipt["run_id"]}.{receipt["attempt"]}.json'
        or hashlib.sha256(compressed).hexdigest() != receipt["snapshot_sha256"]
        or receipt["scope"] != "PUBLIC_RESEARCH_ONLY" or receipt["mode"] != "TRACK_ONLY"
        or receipt["status"] != "RECORDED" or dt(receipt["captured_utc"]) > published):
        raise ValueError("bad receipt identity, hash, scope or clock")
    return published, receipt, json.loads(gzip.decompress(compressed)), path

def probability(r):
    p, q = float(r["raw_home_probability"]), float(r["raw_away_probability"])
    if not (0 <= p <= 1 and 0 <= q <= 1 and abs(p+q-1) <= 1e-6):
        raise ValueError("invalid probability")
    return p

def fresh(receipt, source, published):
    s = receipt["sources"][source]
    stamp = dt(s["source_timestamp"])
    return (s["status"] == "FRESH" and SHA.fullmatch(s["source_sha256"])
            and stamp <= dt(receipt["captured_utc"]) <= published)

def assemble(pairs):
    forecasts, labels = {}, {}
    conflicts, count = set(), Counter()
    for available, receipt, snap, path in sorted(pairs, key=lambda item: item[0]):
        count["verified_pairs"] += 1
        if fresh(receipt, "outcomes", available):
            for r in snap["outcomes"]["predictions"]:
                try:
                    k = identity(r)
                    start = k[-1]
                    cutoff = dt(r["cutoff_utc"])
                    predicted, observed = dt(r["prediction_utc"]), dt(r["observed_utc"])
                    p = probability(r)
                    if (r["status"] != "RESEARCH_FORECAST" or r["mode"] != "TRACK_ONLY"
                        or r["model_version"] != "v1.6_raw" or not SHA.fullmatch(r["model_sha256"])
                        or not start-timedelta(hours=4) <= predicted <= observed <= available
                        or available > cutoff or cutoff > start-timedelta(hours=1)):
                        count["forecast_rejected"] += 1
                        continue
                    key = (*k, r["model_sha256"])
                    # First verifiably published eligible forecast, never revised.
                    if key not in forecasts:
                        forecasts[key] = dict(sport=k[0], event_id=k[1], home_id=k[2], away_id=k[3],
                            start=start, prediction_available=available, p=p,
                            model_sha256=r["model_sha256"], prediction_receipt=path)
                except (KeyError, ValueError, TypeError):
                    count["forecast_invalid"] += 1
        if fresh(receipt, "history", available):
            for r in snap["history"]["games"]:
                try:
                    k = identity(r)
                    h, a = float(r["home_score"]), float(r["away_score"])
                    if (r["state"] != "post" or r["source"] != "ESPN final scoreboard"
                        or k[-1] >= available or not math.isfinite(h) or not math.isfinite(a)
                        or min(h,a)<0 or h==a or h%1 or a%1):
                        count["label_rejected"] += 1
                        continue
                    y = int(h>a)
                    if k in labels and labels[k][2] != (h,a):
                        conflicts.add(k)
                    labels.setdefault(k, (available,y,(h,a),path))
                except (KeyError, ValueError, TypeError):
                    count["label_invalid"] += 1
    rows = []
    for key, pred in forecasts.items():
        k = key[:-1]
        if k in conflicts:
            count["conflicting_final"] += 1
        elif k not in labels:
            count["pending_final"] += 1
        else:
            available,y,score,path = labels[k]
            if pred["prediction_available"] < available:
                rows.append(dict(pred, label_available=available, y=y, final_receipt=path))
    count.update(eligible_forecasts=len(forecasts), matched_labels=len(rows))
    return sorted(rows, key=lambda row: (row["prediction_available"],row["sport"],row["event_id"])), dict(count)

def clamp(p):
    return max(1e-6,min(1-1e-6,p))

def logit(p):
    p=clamp(p)
    return math.log(p/(1-p))

def sigmoid(x):
    return 1/(1+math.exp(-max(-40,min(40,x))))

def fit(rows):
    count = Counter(r["y"] for r in rows)
    if len(rows)<MIN_TRAIN or min(count[0],count[1])<MIN_CLASS:
        return None
    # Fixed L2 regularization toward the untouched baseline, no holdout tuning.
    a,b = 0.,1.
    for _ in range(400):
        g0,g1 = 0.,0.
        for r in rows:
            x=logit(r["p"])
            err=sigmoid(a+b*x)-r["y"]
            g0+=err; g1+=err*x
        a-=.05*(g0/len(rows)+.02*a)
        b=max(0., b-.05*(g1/len(rows)+.02*(b-1)))
    return a,b

def metrics(rows, key):
    if not rows:
        return None
    n=len(rows)
    return {"n":n,"accuracy":sum((r[key]>=.5)==bool(r["y"]) for r in rows)/n,
            "brier":sum((r[key]-r["y"])**2 for r in rows)/n,
            "log_loss":-sum(r["y"]*math.log(clamp(r[key]))+(1-r["y"])*math.log(1-clamp(r[key])) for r in rows)/n}

def evaluate(rows, as_of):
    groups=defaultdict(list)
    for r in rows:
        if r["label_available"]<=as_of:
            groups[(r["sport"],r["model_sha256"])].append(r)
    report=[]
    for (sport,model),rs in sorted(groups.items()):
        scored=[]
        for r in rs:
            train=[x for x in rs if x["event_id"]!=r["event_id"] and
                   x["label_available"]<=r["prediction_available"]-timedelta(hours=EMBARGO_HOURS)]
            params=fit(train)
            if params is not None:
                scored.append(dict(r, calibrated_p=sigmoid(params[0]+params[1]*logit(r["p"]))))
        training=[r for r in rs if r["label_available"]<=as_of-timedelta(hours=EMBARGO_HOURS)]
        params=fit(training)
        report.append(dict(sport=sport, model_sha256=model, matched=len(rs),
                       training_count=len(training), training_classes=dict(Counter(r["y"] for r in training)),
                       fit_status="FIT_RESEARCH_ONLY" if params else "INSUFFICIENT_VERIFIED_LABELS",
                       coefficients=list(params) if params else None,
                       paired_raw=metrics(scored,"p"), paired_calibrated=metrics(scored,"calibrated_p"),
                       evaluation_status="RESEARCH_ONLY" if len(scored)>=100 else "INSUFFICIENT_OUT_OF_SAMPLE"))
    return report

class Tests(unittest.TestCase):
    def test_fit_gates(self):
        self.assertIsNone(fit([{"p":.8,"y":1}]*200))
        self.assertIsNone(fit([{"p":.8,"y":1},{"p":.2,"y":0}]*99))
    def test_learns_and_improves(self):
        rows=[{"p":.8,"y":int(i%4==0)} for i in range(400)]
        params=fit(rows)
        self.assertIsNotNone(params)
        q=sigmoid(params[0]+params[1]*logit(.8))
        self.assertLess(abs(q-.25),abs(.8-.25))
    def test_walk_forward_embargo(self):
        t=dt("2026-01-01T00:00:00Z")
        rows=[dict(sport="NBA",model_sha256="a"*64,event_id=str(i),p=.7,y=i%2,
              prediction_available=t+timedelta(hours=i),label_available=t+timedelta(hours=i+3)) for i in range(225)]
        r=evaluate(rows,t+timedelta(hours=250))[0]
        self.assertIsNone(r["paired_raw"]) # never 200 earlier labels past 24-hour gap
        self.assertEqual(r["fit_status"],"FIT_RESEARCH_ONLY")
    def test_score_no_future(self):
        t=dt("2026-01-01T00:00:00Z")
        rows=[dict(sport="NBA",model_sha256="a"*64,event_id=str(i),p=.7,y=i%2,
              prediction_available=t,label_available=t+timedelta(hours=3)) for i in range(300)]
        self.assertEqual(evaluate(rows,t),[])
        self.assertIsNone(evaluate(rows,t+timedelta(hours=48))[0]["paired_raw"])
    def test_bad_marker(self):
        with self.assertRaises(ValueError):
            read_pair({"verification_log":"echo VERIFIED_DURABLE_RESEARCH_RECEIPT", "job_id":1})
    def test_archive_cutoff_and_conflict(self):
        t=dt("2026-01-01T00:00:00Z")
        def stamp(x): return x.isoformat()
        base=dict(sport="NBA",event_id="1",home_id="h",away_id="a",start_utc=stamp(t+timedelta(hours=2)))
        pred=dict(base, prediction_utc=stamp(t),observed_utc=stamp(t),cutoff_utc=stamp(t+timedelta(hours=1)),
                  status="RESEARCH_FORECAST",mode="TRACK_ONLY", model_version="v1.6_raw",model_sha256="a"*64,
                  raw_home_probability=.6,raw_away_probability=.4)
        final=dict(base,state="post",source="ESPN final scoreboard",home_score=100,away_score=90)
        def pair(time,predictions,finals):
            src=dict(status="FRESH",source_sha256="a"*64,source_timestamp=stamp(time))
            return time,dict(captured_utc=stamp(time),sources={"outcomes":src,"history":src}),dict(
                outcomes={"predictions":predictions},history={"games":finals}),stamp(time)
        good=pair(t,[pred],[])
        late=pair(t+timedelta(minutes=61),[pred],[])
        end=pair(t+timedelta(hours=5),[],[final])
        self.assertEqual(assemble([late,end])[1]["matched_labels"],0)
        self.assertEqual(assemble([good,end])[0][0]["y"],1)
        revised=pair(t+timedelta(hours=6),[],[dict(final,home_score=99)])
        self.assertEqual(assemble([good,end,revised])[1]["conflicting_final"],1)
    def test_match_team_identity(self):
        t=dt("2026-01-01T00:00:00Z")
        r=dict(sport="NFL",event_id="1",home_id="h",away_id="a",start_utc=t.isoformat())
        self.assertNotEqual(identity(r),identity(dict(r,home_id="a",away_id="h")))
    def test_metrics(self):
        self.assertAlmostEqual(metrics([{"p":.8,"y":1}],"p")["brier"],.04)
    def test_wrong_probability(self):
        with self.assertRaises(ValueError):
            probability(dict(raw_home_probability=.9,raw_away_probability=.9))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest")
    p.add_argument("--cache")
    p.add_argument("--output")
    p.add_argument("--inspect",action="store_true",help="validate archive evidence without fitting")
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--as-of", help="UTC evaluation timestamp; required for fit")
    args=p.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful() else 1
    if not args.manifest or not args.output or (not args.inspect and not args.as_of):
        p.error("manifest, output and explicit as-of timestamp for fit required")
    if not args.inspect:
        from zoneinfo import ZoneInfo
        if not 2 <= datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York")).hour < 3:
            p.error("real-data fit restricted to 02:00–03:00 Eastern")
    manifest_bytes=Path(args.manifest).read_bytes()
    entries=json.loads(manifest_bytes)
    pairs=[]; errors=[]
    now=datetime.now(timezone.utc)
    as_of=dt(args.as_of) if args.as_of else now
    if as_of>now: p.error("as-of cannot be in the future")
    for entry in entries:
        try:
            pair=read_pair(entry,args.cache)
            if pair[0]>as_of:
                raise ValueError("publication after as-of")
            pairs.append(pair)
        except Exception as e:
            errors.append({"job_id":entry.get("job_id"),"reason":str(e)})
    rows,counts=assemble(pairs)
    out=dict(version=VERSION,mode="TRACK_ONLY",scope="PUBLIC_RESEARCH_ONLY",as_of=as_of.isoformat(),
             manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             thresholds=dict(min_train=MIN_TRAIN,min_class=MIN_CLASS,embargo_hours=EMBARGO_HOURS),
             status="INSPECT_ONLY" if args.inspect else "RESEARCH_ONLY",counts=counts,
             invalid_entries=errors,models=[] if args.inspect else evaluate(rows,as_of),
             production_eligible=False)
    with open(args.output,"x") as f: json.dump(out,f,indent=2); f.write("\n")
    print(json.dumps(out,indent=2))
    return 0 if pairs and not errors else 2

if __name__=="__main__":
    raise SystemExit(main())
