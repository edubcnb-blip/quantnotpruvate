import tempfile
import unittest
from pathlib import Path
import pandas as pd
from torch_prospective import run, upcoming_games, MODELS, grade_report


class ProspectiveTests(unittest.TestCase):
    def setUp(self):
        self.now=pd.Timestamp("2026-12-19T03:00:00Z")
        self.history=[dict(sport="NBA",event_id=str(i),date=self.now-pd.Timedelta(days=200-i),
                           home_id="a",away_id="b",home_score=105 if i%2 else 90,away_score=98)
                      for i in range(195)]
        self.start=self.now+pd.Timedelta(hours=8)
        self.fixture=dict(id="future",sport="NBA",start=self.start.isoformat(),status="Scheduled",
                          teams={"home":{"id":"a"},"away":{"id":"b"}})
        self.snapshot={"updated_utc":self.now.isoformat(),"games":[self.fixture]}
        self.weights=Path(tempfile.gettempdir())/"nonexistent-quant-weights.json"

    def test_snapshot_cutoffs(self):
        self.assertEqual(len(upcoming_games(self.snapshot,self.now)[0]),1)
        stale=dict(self.snapshot,updated_utc=(self.now-pd.Timedelta(hours=13)).isoformat())
        self.assertEqual(upcoming_games(stale,self.now)[0],[])
        self.assertEqual(upcoming_games(self.snapshot,self.start)[0],[])
        live=dict(self.snapshot,games=[dict(self.fixture,status="In Progress")])
        self.assertEqual(upcoming_games(live,self.now)[0],[])

    def test_first_forecast_and_grade(self):
        ledger,report=run(self.snapshot,self.history,[],self.now,self.weights)
        self.assertEqual(report["new_forecasts"],1)
        self.assertEqual(set(ledger[0]["probabilities"]),set(MODELS))
        self.assertEqual(ledger[0]["status"],"PENDING")
        later,report=run(self.snapshot,self.history,ledger,self.now+pd.Timedelta(hours=1),self.weights)
        self.assertEqual(later,ledger)
        self.assertEqual(report["new_forecasts"],0)
        final=dict(sport="NBA",event_id="future",date=self.start,home_id="a",away_id="b",
                   home_score=110,away_score=95)
        no_final,_=grade_report(self.history,ledger,self.start+pd.Timedelta(hours=3))
        self.assertEqual(no_final[0]["status"],"PENDING")
        from unittest.mock import patch
        with patch("torch_prospective.fit",side_effect=AssertionError("Must never fit")):
            early,grade=grade_report(self.history+[final],ledger,self.start+pd.Timedelta(hours=3))
        self.assertEqual(early[0]["status"],"GRADED")
        self.assertEqual(grade["newly_graded"],1)
        self.assertEqual(grade["new_forecasts"],0)
        self.assertEqual(early[0]["probabilities"],ledger[0]["probabilities"])
        repeated,grade=grade_report(self.history+[final],early,self.start+pd.Timedelta(hours=4))
        self.assertEqual(repeated,early)
        self.assertEqual(grade["newly_graded"],0)
        graded,report=run(self.snapshot,self.history+[final],ledger,self.start+pd.Timedelta(days=2),self.weights)
        self.assertEqual(graded[0]["status"],"GRADED")
        self.assertEqual(graded[0]["probabilities"],ledger[0]["probabilities"])
        self.assertEqual(report["sports"]["NBA"]["metrics"]["ADAPTIVE"]["samples"],1)
        self.assertEqual(report["sports"]["NBA"]["milestones"],[])

    def test_mismatched_game_not_graded(self):
        ledger,_=run(self.snapshot,self.history,[],self.now,self.weights)
        final=dict(sport="NBA",event_id="future",date=self.start,home_id="b",away_id="a",
                   home_score=110,away_score=95)
        graded,report=run(self.snapshot,self.history+[final],ledger,self.start+pd.Timedelta(days=2),self.weights)
        self.assertEqual(graded[0]["status"],"MISMATCH")
        self.assertEqual(report["sports"]["NBA"]["graded"],0)

if __name__=="__main__":
    unittest.main()
