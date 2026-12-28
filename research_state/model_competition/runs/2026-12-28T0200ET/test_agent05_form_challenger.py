import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from agent05_form_challenger import *

START="2026-12-21T20:00:00Z"
def row():
    return {"sport":"NBA","event_id":"1","home":"H","away":"A","home_id":"12","away_id":"34",
            "start_utc":START,"prediction_utc":"2026-12-21T17:00:00Z","observed_utc":"2026-12-21T17:10:00Z",
            "cutoff_utc":"2026-12-21T19:00:00Z","model_version":"v1.6_raw","model_sha256":CHAMPION,
            "model":"LR","mode":"TRACK_ONLY","status":"RESEARCH_FORECAST","home_sample":10,"away_sample":10,
            "home_win_pct":.7,"away_win_pct":.3,"raw_home_probability":.6,"raw_away_probability":.4,
            "result":"CORRECT","predicted_winner":"H","actual_winner":"H","final_home_score":100,"final_away_score":90,
            "final_identity_verified":True,"final_home_id":"12","final_away_id":"34","final_start_utc":START}
def final():
    return {"sport":"NBA","event_id":"1","start_utc":START,"home":"H","away":"A","home_id":"12","away_id":"34",
            "state":"post","source":"ESPN final scoreboard","home_score":100,"away_score":90}
def inputs():
    return {"model_version":"v1.6_raw","model_sha256":CHAMPION,"mode":"TRACK_ONLY","model_source_latest_utc":"2026-12-01T03:00:00Z",
            "generated_utc":"2026-12-22T02:00:00Z","results":[row()],"locked_results":[row()],"predictions":[]}, {"generated_utc":"2026-12-22T02:05:00Z","games":[final()]}
class Tests(unittest.TestCase):
    def test_neutral_symmetry(self):
        a=row(); a["away_win_pct"]=a["home_win_pct"]
        self.assertEqual(probability(a),.5)
    def test_stronger_home(self):
        self.assertGreater(probability(row()),.5)
    def test_swapping_sides(self):
        a=row(); a["away_win_pct"],a["home_win_pct"]=a["home_win_pct"],a["away_win_pct"]
        self.assertAlmostEqual(probability(a)+probability(row()),1)
    def test_zero_one_rates_finite(self):
        a=row(); a.update(home_win_pct=1,away_win_pct=0)
        self.assertLess(probability(a),1)
    def test_label_and_champion_not_used(self):
        a=row(); a.update(result="INCORRECT",actual_winner="A",raw_home_probability=.01,final_home_score=0)
        self.assertEqual(probability(a),probability(row()))
    def test_invalid_samples(self):
        for v in (0,2,3.5,True,"10",float("inf")):
            with self.subTest(v=v),self.assertRaises(ValueError): probability(row()|{"home_sample":v})
    def test_invalid_rates(self):
        for v in (-.1,1.1,True,".8",float("nan")):
            with self.subTest(v=v),self.assertRaises(ValueError): probability(row()|{"away_win_pct":v})
    def test_timestamp_zone(self):
        with self.assertRaises(ValueError): stamp("2026-12-21T17:00:00")
    def test_invalid_identity(self):
        self.assertEqual(index([row()|{"event_id":True}])[1],1)
    def test_duplicate_events(self):
        duplicate=row()|{"start_utc":"2026-12-24T20:00:00Z"}
        self.assertEqual(index([row(),duplicate]),({},2))
    def test_accepted_pair(self):
        a,b=inputs(); r=evaluate(a,b)
        self.assertEqual(r["cohorts"]["original"]["overall"]["challenger"]["n"],1)
        self.assertEqual(r["cohorts"]["locked"]["overall"]["champion"]["n"],1)
    def test_bad_hash(self):
        a,b=inputs(); a["model_sha256"]="wrong"
        with self.assertRaises(ValueError): evaluate(a,b)
    def test_pregame_boundary(self):
        a,b=inputs(); a["results"][0]["prediction_utc"]=START
        self.assertEqual(evaluate(a,b)["cohorts"]["original"]["overall"]["challenger"]["n"],0)
    def test_lock_window(self):
        a,b=inputs(); a["locked_results"][0]["observed_utc"]="2026-12-21T19:01:00Z"
        self.assertEqual(evaluate(a,b)["cohorts"]["locked"]["overall"]["challenger"]["n"],0)
    def test_team_id_missing(self):
        a,b=inputs(); del b["games"][0]["home_id"]
        self.assertEqual(evaluate(a,b)["cohorts"]["original"]["overall"]["challenger"]["n"],0)
    def test_team_id_mismatch(self):
        a,b=inputs(); b["games"][0]["away_id"]="99"
        self.assertEqual(evaluate(a,b)["cohorts"]["locked"]["overall"]["challenger"]["n"],0)
    def test_wrong_score(self):
        a,b=inputs(); b["games"][0]["home_score"]=101
        self.assertEqual(evaluate(a,b)["cohorts"]["original"]["overall"]["challenger"]["n"],0)
    def test_boolean_scores(self):
        a,b=inputs(); b["games"][0]["home_score"]=True
        self.assertEqual(evaluate(a,b)["cohorts"]["original"]["overall"]["challenger"]["n"],0)
    def test_tie(self):
        a,b=inputs(); b["games"][0]["away_score"]=100
        self.assertEqual(evaluate(a,b)["cohorts"]["locked"]["overall"]["challenger"]["n"],0)
    def test_no_games_null(self):
        self.assertIsNone(metrics([],"challenger")["accuracy"])
    def test_metrics_no_call_half(self):
        self.assertEqual(metrics([{"challenger":.5,"y":1}],"challenger")["accuracy"],.5)
    def test_future_prediction_excluded(self):
        a,b=inputs(); a["generated_utc"]="2026-12-21T16:00:00Z"; a["predictions"]=[row()]
        self.assertEqual(evaluate(a,b)["snapshot_inference"]["eligible_count"],0)
    def test_snapshot_inference(self):
        a,b=inputs(); a["generated_utc"]="2026-12-21T17:30:00Z"; a["predictions"]=[row()]
        self.assertEqual(evaluate(a,b)["snapshot_inference"]["eligible_count"],1)
    def test_file_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a";p.write_text("{}")
            with self.assertRaises(ValueError): load(p,"0"*64)
    def test_cli_model_hash_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            r=subprocess.run([sys.executable,str(Path(__file__).with_name("agent05_form_challenger.py")),"none","none",
              "--model-sha256","bad","--outcomes-sha256","bad","--finals-sha256","bad"],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["status"],"BLOCKED_INPUT")
if __name__=="__main__": unittest.main()
