import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from audit_history import archive, parse_final
from audit_boxscores import parse_boxscore
from audit_context import persist, load
from audit_advanced import Elo, examples, evidence_values, read_evidence, probability_fit
from audit_validation import assess


def demo(now,n=200):
    return [dict(sport="NBA",event_id=str(i),date=now-pd.Timedelta(days=n+4-i),
                home_id="a",away_id="b",home_score=100 if i%2 else 85,away_score=95,
                neutral_site=False,season=2026 if i<100 else 2027) for i in range(n)]


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.now=pd.Timestamp("2026-12-22T00:00Z")
    def test_archive_bounded_and_resume(self):
        calls=[]
        def fetch(s,d):
            calls.append((s,d)); return {"events":[]}
        with tempfile.TemporaryDirectory() as d:
            a=archive(d,fetch,self.now,3)
            b=archive(d,fetch,self.now,3)
            self.assertEqual(a["requests"],3); self.assertEqual(b["requests"],3)
            self.assertEqual(len(set(calls)),6)
    def test_final_identity_and_boxscore(self):
        event=dict(id="e",date="2026-12-20T00:00Z",status={"type":{"completed":True}},
                   season={"year":2027},competitions=[{"neutralSite":False,"competitors":[
                   {"homeAway":"home","score":"100","team":{"id":"a"}},
                   {"homeAway":"away","score":"95","team":{"id":"b"}}]}])
        r=parse_final("NBA",event,self.now)
        self.assertEqual(r["season"],"2027")
        self.assertIsNone(parse_final("NBA",dict(event,status={"type":{"completed":False}}),self.now))
        stats=[dict(name=k,displayValue=v) for k,v in (("fieldGoalsMade-fieldGoalsAttempted","38-80"),
            ("freeThrowsMade-freeThrowsAttempted","15-20"),("offensiveRebounds","10"),("turnovers","12"))]
        summary={"header":{"id":"e","competitions":[{"status":{"type":{"completed":True}}}]},
                 "boxscore":{"teams":[{"team":{"id":team},"statistics":stats} for team in ("a","b")]}}
        result=parse_boxscore("NBA",r,summary)
        self.assertAlmostEqual(result["a"]["possessions"],90.8)
        self.assertAlmostEqual(result["a"]["off_rating"],10000/90.8)
    def test_elo_neutral_and_regression(self):
        r=demo(self.now,10)[0]; e=Elo("NBA")
        self.assertGreater(e.probability(r),.5)
        self.assertAlmostEqual(e.probability(dict(r,neutral_site=True)),.5)
        e.update(r); rating=e.ratings["a"]
        self.assertLess(abs(e.rating("a","2028")-1500),abs(rating-1500))
        self.assertEqual(e.ratings["a"],rating)
    def test_evidence_immutable_and_no_future(self):
        start=self.now; obs=dict(sport="NBA",event_id="e",home_id="a",away_id="b",
             source="ESPN_EVENT_SUMMARY",state="pre",start_utc=start.isoformat(),
             observed_utc=(start-pd.Timedelta(hours=2)).isoformat(),
             reported_injuries=[dict(team_id="a",athlete_id="1",reported_status="Out")])
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(persist(d,[obs]),1); self.assertEqual(persist(d,[obs]),0)
            ev=load(d); idx=read_evidence(ev); row=dict(sport="NBA",event_id="e",date=start)
            self.assertEqual(evidence_values(idx,row,"a",start)[-2],1)
            self.assertTrue(np.isnan(evidence_values(idx,row,"a",start-pd.Timedelta(hours=3))[-2]))
    def test_features_ignore_target_score_and_future(self):
        data=demo(self.now)
        a=examples(data,self.now)
        modified=[dict(r) for r in data]; modified[-1]["home_score"]=999
        b=examples(modified,self.now)
        self.assertTrue(np.allclose(a[-1]["x"],b[-1]["x"],equal_nan=True))
        self.assertTrue(np.isnan(a[-1]["x"][-1]))
    def test_stack_minimum_and_batch(self):
        prior=[dict(actual=i%2,p=.8 if i%2 else .2) for i in range(200)]
        self.assertIsNone(probability_fit(prior[:199],[{"p":.7}],("p",)))
        self.assertGreater(probability_fit(prior,[{"p":.8}],("p",))[0],.5)
        result=assess(demo(self.now),self.now,self.now-pd.Timedelta(days=40),days=100)
        nba=result["sports"]["NBA"]
        self.assertGreater(nba["development_samples"],0)
        self.assertGreater(nba["holdout_samples"],0)
        self.assertIn("REST",nba["ablation_development"])
        self.assertEqual(result["mode"],"TRACK_ONLY")
        self.assertEqual(result["promotion"],"BLOCKED_TIMESTAMPED_PROSPECTIVE_HOLDOUT_REQUIRED")
    @unittest.skipUnless(importlib.util.find_spec("torch"),"Torch optional locally")
    def test_torch_refit(self):
        from audit_torch import refit_predict
        rng=np.random.default_rng(42)
        x=rng.normal(size=(180,5)); x[::10,2]=np.nan
        y=(x[:,0]>0).astype(int); dates=pd.date_range("2025-01-01",periods=180,tz="UTC")
        p,meta=refit_predict(x,y,dates,x[:10])
        self.assertEqual(meta["refit_games"],180)
        self.assertTrue(np.all(np.isfinite(p)))


if __name__=="__main__": unittest.main()
