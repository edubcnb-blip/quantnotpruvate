#!/usr/bin/env python3
"""Actual frozen evidence checks; run from any directory with -- no model training."""
import json,hashlib,math,subprocess,sys,unittest
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta
BASE=Path(__file__).resolve().parent
INPUT=BASE.parent/"inputs"
def load(p):return json.loads(Path(p).read_bytes())
def key(r):return r['sport'],str(r['event_id']),r['start_utc']
class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=load(BASE/"champion_replay_actual.json"); cls.s=load(INPUT/"outcome_predictions.json"); cls.h=load(INPUT/"historical_results.json"); cls.i=load(BASE/"incremental_diagnostic_result.json");cls.d=load(BASE/"error_diagnostic_result.json")
    def test_input_sha_and_blob_pins(self):
        expected=[("models.zip","60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338","3e2fc6142bf899b62d6f4d11f18c544c2d825815"),("outcome_predictions.json","ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146","3ecd61191e0e3ea31c6c53778e9c3341125b7137"),("historical_results.json","f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde","92e4da06c97101079c5037d07b1931f1fe20e621")]
        for n,s,g in expected:
            b=(INPUT/n).read_bytes();self.assertEqual(hashlib.sha256(b).hexdigest(),s);self.assertEqual(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),g)
    def test_identity_model(self):
        self.assertEqual(self.s["model_version"],"v1.6_raw");self.assertEqual(self.s["model_sha256"],self.r["source_hashes"][0]);self.assertEqual(self.s["mode"],"TRACK_ONLY")
    def test_replay_tolerance(self):
        self.assertEqual(sum(x["matching_probability_1e_10"] for x in self.r["replay"].values()),1747)
        for x in self.r["replay"].values():self.assertEqual(x["replayed"],x["matching_probability_1e_10"]);self.assertEqual(x["mismatch"],0);self.assertLessEqual(x["max_abs_error"],1e-10)
    def test_duplicate_keys_and_counts(self):
        for rows in [self.s["results"],self.s["locked_results"],self.h["games"]]:self.assertEqual(len({key(r) for r in rows}),len(rows))
        self.assertEqual(tuple(map(len,(self.s["results"],self.s["locked_results"],self.h["games"]))),(1041,706,907))
    def test_binary_finals_agree_exactly(self):
        hist={key(g):g for g in self.h["games"]}
        for kind,raw in (("original","results"),("locked","locked_results")):
            ix={key(r):r for r in self.s[raw]}
            for r in self.r["cohorts"][kind]["records"]:
                a,b=ix[key(r)],hist[key(r)]
                self.assertEqual(a["home"],b["home"]);self.assertEqual(a["away"],b["away"]);self.assertEqual(b["state"],"post");self.assertEqual(a["final_home_score"],b["home_score"]);self.assertEqual(a["final_away_score"],b["away_score"]);self.assertEqual(r["y"],int(b["home_score"]>b["away_score"]));self.assertEqual(r["p"],a["raw_home_probability"])
    def test_independently_recompute_metrics(self):
        for c in self.r["cohorts"].values():
            rows=c["records"];m=c["metrics"];n=len(rows)
            self.assertEqual(n,m["n"]);self.assertAlmostEqual(sum(float((r["p"]>.5)==bool(r["y"])) if r["p"]!=.5 else .5 for r in rows)/n,m["accuracy"])
            self.assertAlmostEqual(sum((r["p"]-r["y"])**2 for r in rows)/n,m["brier"])
            q=lambda p:max(1e-7,min(1-1e-7,p))
            self.assertAlmostEqual(-sum(r["y"]*math.log(q(r["p"]))+(1-r["y"])*math.log1p(-q(r["p"])) for r in rows)/n,m["log_loss"])
    def test_sport_count_conservation(self):
        for c in self.r["cohorts"].values():
            self.assertEqual(Counter(r["sport"] for r in c["records"]),Counter({k:v["metrics"]["n"] for k,v in c["by_sport"].items() if v["metrics"]}))
    def test_eligible_observed_lock_policy(self):
        ix={key(r):r for r in self.s["locked_results"]}
        for r in self.r["cohorts"]["locked"]["records"]:
            a=ix[key(r)];s,p,o,c=map(datetime.fromisoformat,(a["start_utc"],a["prediction_utc"],a["observed_utc"],a["cutoff_utc"]))
            self.assertEqual(c,s-timedelta(hours=1));self.assertLessEqual(s-timedelta(hours=4),o);self.assertLessEqual(p,o);self.assertLessEqual(o,c)
    def test_strict_publication_not_inferred(self):
        self.assertFalse(any(r.get("publication_verified") is True for r in self.s["locked_results"]));valid=0
        for r in self.s["locked_results"]:
            t=[datetime.fromisoformat(r[k]) if r.get(k) else None for k in ("prediction_utc","observed_utc","lock_confirmed_utc","cutoff_utc","start_utc")]
            if all(t) and t[0]<=t[1]<=t[2]<=t[3]<=t[4]-timedelta(hours=1): valid+=1
        self.assertEqual(valid,41);self.assertEqual(self.r["cohorts"]["locked"]["timely_lock_confirmation_count"],39);self.assertEqual(self.r["cohorts"]["locked"]["verified_strict_competition_count"],0)
    def test_increment_no_revised_old_records(self):
        prior=load(BASE/"../../dec31/agent06/champion_replay_actual.json")
        for k,c in self.i["cohorts"].items():
            old={key(r):(r["p"],r["y"]) for r in prior["cohorts"][k]["records"]};new={key(r):(r["p"],r["y"]) for r in self.r["cohorts"][k]["records"]}
            self.assertTrue(old.keys()<=new.keys());self.assertTrue(all(new[x]==v for x,v in old.items()));self.assertEqual(len(new)-len(old),c["added"])
            added={"original":62,"locked":61}[k]
            self.assertEqual(c["added"],added);self.assertEqual(c["removed"],0);self.assertEqual(c["changed_p_or_y_count"],0);self.assertEqual(c["current"],c["previous"]+added)
    def test_same_event_analysis_deduped(self):
        a,b=[{key(r):r for r in self.r["cohorts"][k]["records"]} for k in ("original","locked")]
        ids=set(a)&set(b);self.assertEqual(len(ids),560);self.assertTrue(all(a[k]["y"]==b[k]["y"] for k in ids));self.assertEqual(self.d["same_event_original_vs_locked"]["all"]["n"],560)
    def test_negative_hash_guard(self):
        q=subprocess.run([sys.executable,str(BASE/"champion_replay.py"),str(INPUT/"historical_results.json"),str(INPUT/"outcome_predictions.json"),str(INPUT/"historical_results.json")],capture_output=True,text=True)
        self.assertNotEqual(q.returncode,0);self.assertIn("Pinned bytes do not match",q.stderr);self.assertEqual(q.stdout,"")
if __name__=="__main__":unittest.main(verbosity=2)
