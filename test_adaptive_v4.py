import importlib.util
import json
import unittest
import numpy as np
import pandas as pd
from adaptive_v4 import train,capture,score,weights,grade,select_production,VERSION
from unittest.mock import patch
from audit_advanced import examples

NOW=pd.Timestamp("2026-12-22T20:00:00Z")

def history(n=220):
    return [dict(sport="NBA",event_id=str(i),date=NOW-pd.Timedelta(days=n+2-i),
                 home_id="h",away_id="a",home_score=100 if i%2 else 80,away_score=90,neutral_site=False,season=2026) for i in range(n)]

def matchup(start=None):
    start=start or NOW+pd.Timedelta(hours=2)
    c=dict(sport="NBA",event_id="future",home_id="h",away_id="a",start_utc=start.isoformat(),observed_utc=(NOW-pd.Timedelta(minutes=5)).isoformat(),state="pre",source="ESPN_SCOREBOARD",neutral_site=False)
    g=dict(c,date=start,scoreboard_context=c)
    r=dict(c,status="RESEARCH_FORECAST",prediction_utc=(NOW-pd.Timedelta(minutes=8)).isoformat(),raw_home_probability=.6,model_sha256="champion",locked=False)
    return g,r

class V4(unittest.TestCase):
    def test_prospective_and_immutable(self):
        h=history();g,r=matchup()
        package=train(h,NOW-pd.Timedelta(hours=1))
        ledger,report=capture([g],h,{"predictions":[r]},NOW,package,[],package_sha="abc")
        self.assertEqual(len(ledger),1)
        self.assertEqual(ledger[0]["status"],"PAIRED_SHADOW")
        self.assertIn("LR",ledger[0]["components"])
        self.assertIn("MARGIN",ledger[0]["components"])
        self.assertEqual(ledger[0]["captured_utc"],NOW.isoformat())
        json.dumps(report,allow_nan=False)
        original=dict(ledger[0])
        ledger,report=capture([g],h,{"predictions":[dict(r,raw_home_probability=.9)]},NOW,package,ledger)
        self.assertEqual(ledger,[original])
        actual=dict(sport="NBA",event_id="future",date=g["date"],home_id="a",away_id="h",home_score=80,away_score=95)
        grade(ledger,h+[actual],NOW+pd.Timedelta(hours=4))
        self.assertEqual(ledger[0]["actual"],1)
        self.assertEqual(ledger[0]["champion"],.6)

    def test_pre_cutoff_and_timestamped_schedule(self):
        g,r=matchup(NOW+pd.Timedelta(minutes=59))
        ledger,_=capture([g],history(),{"predictions":[r]},NOW,None,[])
        self.assertFalse(ledger)
        g,r=matchup()
        ledger,_=capture([g],history(),{"predictions":[r]},NOW,None,[])
        self.assertEqual(ledger[0]["status"],"CHALLENGER_UNAVAILABLE")
        g["scoreboard_context"]["observed_utc"]=(NOW+pd.Timedelta(minutes=1)).isoformat()
        ledger,_=capture([g],history(),{"predictions":[r]},NOW,None,[])
        self.assertFalse(ledger)

    def test_historical_features_not_changed_by_future_targets(self):
        h=history();g,r=matchup()
        old=examples(h,NOW); new=examples(h,NOW,upcoming=[g])
        self.assertTrue(np.allclose(old[-1]["x"],new[-2]["x"],equal_nan=True))
        self.assertIsNone(new[-1]["actual"])
        self.assertIsNone(new[-1]["margin"])

    def test_gate_is_not_promotion(self):
        rows=[]
        for i in range(220):
            actual=i%2; start=NOW+pd.Timedelta(days=i//10)
            rows.append(dict(sport="NBA",event_id=str(i),start_utc=start.isoformat(),grade="GRADED",actual=actual,
                champion=.5,adaptive=.9 if actual else .1,equal=.8 if actual else .2,
                components={"LR":.9 if actual else .1},model_set="LR",champion_sha="old"))
        result=score(rows)["NBA"]["cohorts"][0]
        self.assertTrue(result["eligible_for_review"])
        self.assertEqual(result["fixed_cohort_size"],200)
        self.assertFalse(score(rows[:100])["NBA"]["cohorts"][0]["eligible_for_review"])
        self.assertEqual(weights([],["LR","GB"]),{"LR":.5,"GB":.5})
        json.dumps(result,allow_nan=False)


    def test_reviewed_cutover_and_fallbacks(self):
        h=history();g,r=matchup()
        r.update(home="Home",away="Away",predicted_winner="Home",raw_away_probability=.4)
        package=train(h,NOW-pd.Timedelta(hours=1))
        ledger=[]
        for i in range(220):
            actual=i%2; start=NOW-pd.Timedelta(days=30-i//10)
            ledger.append(dict(sport="NBA",event_id=f"past{i}",home_id="h",away_id="a",
                start_utc=start.isoformat(),grade="GRADED",actual=actual,
                graded_utc=(start+pd.Timedelta(hours=3)).isoformat(),
                champion=.5,adaptive=.9 if actual else .1,equal=.8 if actual else .2,
                components={"LR":.9 if actual else .1},model_set="LR",champion_sha="champion"))
        approval={"version":VERSION,"approved":[dict(sport="NBA",champion_sha="champion",
                  model_set="LR",reviewed_utc=(NOW-pd.Timedelta(hours=1)).isoformat())]}
        def select(rows=None,model=package,data=ledger,approved=approval,now=NOW):
            return select_production([g],h,rows or [r],now,model,data,approved,package_sha="v4sha")
        with patch("adaptive_v4.predict_components",return_value={"LR":.8}):
            out=select()
            self.assertEqual(out[0]["model_sha256"],"v4sha")
            self.assertEqual(out[0]["model_version"],VERSION)
            self.assertEqual(out[0]["predicted_winner"],"Home")
            self.assertEqual(out[0]["prediction_utc"],NOW.isoformat())
            self.assertFalse(out[0]["calibrated"])
            self.assertEqual(select(approved={}),[r])
            self.assertEqual(select(data=ledger[:100]),[r])
            self.assertEqual(select(model=None),[r])
            stale=dict(package,trained_utc=(NOW-pd.Timedelta(days=3)).isoformat())
            self.assertEqual(select(model=stale),[r])
            locked=dict(r,locked=True)
            self.assertEqual(select(rows=[locked]),[locked])
            self.assertEqual(select(now=NOW+pd.Timedelta(hours=1,minutes=1)),[r])
        with patch("adaptive_v4.predict_components",return_value={"LR":.8,"GB":.9}):
            self.assertEqual(select(),[r])
        self.assertEqual(len(ledger),220)
        self.assertEqual(r["model_sha256"],"champion")

    @unittest.skipUnless(importlib.util.find_spec("torch"),"Torch optional")
    def test_exported_torch_numpy_inference(self):
        from audit_torch import fit_export,predict_export
        rng=np.random.default_rng(1);x=rng.normal(size=(180,5));y=(x[:,0]>0).astype(int)
        m,_=fit_export(x,y,pd.date_range("2025-01-01",periods=180,tz="UTC"))
        p=predict_export(m,x[:10]); self.assertTrue(np.all((p>=0)&(p<=1)))

if __name__=="__main__":unittest.main()
