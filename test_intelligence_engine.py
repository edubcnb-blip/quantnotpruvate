import unittest
import pandas as pd
from intelligence_engine import build_intelligence, joint_bounds, calibration, chronological_elo, VERSION

class IntelligenceTest(unittest.TestCase):
    def setUp(self):
        self.now=pd.Timestamp("2026-12-16T22:00:00Z")
        self.history=[dict(sport="NBA",event_id=str(i),date=self.now-pd.Timedelta(days=30-i),
            home_id="a",away_id="b",home_score=100+i%3,away_score=90) for i in range(20)]
        self.game=dict(sport="NBA",event_id="future",date=self.now+pd.Timedelta(hours=2),
            home_id="a",away_id="b",home="Alpha",away="Beta")
        self.context=dict(sport="NBA",event_id="future",start_utc=self.game["date"].isoformat(),
            home_id="a",away_id="b",state="pre",observed_utc=self.now.isoformat(),
            source="ESPN_EVENT_SUMMARY",injury_report_groups=0,reported_injuries=[])
        self.snapshot={"games":[dict(sport="NBA",id="future",start=self.game["date"].isoformat(),
            event_details={"pregame_context":self.context})]}
    def build(self, games=None, history=None, now=None, snap=None, shadow=(), previous=None):
        return build_intelligence([self.game] if games is None else games,
            self.history if history is None else history,self.now if now is None else now,
            self.snapshot if snap is None else snap,shadow,previous)
    def test_independent_and_evidence(self):
        a=self.build()
        r=a["predictions"][0]
        self.assertEqual(r["research_winner"],"Alpha")
        self.assertEqual(r["confidence_tier"],"PASS")
        self.assertEqual(r["validation"]["status"],"PARTIAL")
        self.assertIn("confirmed_lineups",r["validation"]["unverified"])
        self.assertEqual(r["home_evidence"]["sample"],20)
        b=self.build(games=[dict(self.game,total_markets=[{"line":1000}],odds={"home":100})])
        self.assertEqual(a,b)
    def test_embargo_and_unavailable(self):
        a=self.build()
        late=dict(self.history[-1],event_id="late",date=self.now-pd.Timedelta(hours=1),home_score=0,away_score=999)
        b=self.build(history=self.history+[late])
        self.assertEqual(a["predictions"][0]["model_rows"],b["predictions"][0]["model_rows"])
        self.assertEqual(a["predictions"][0]["home_evidence"],b["predictions"][0]["home_evidence"])
        self.assertNotEqual(a["predictions"][0]["validation"]["schedule_rest"],b["predictions"][0]["validation"]["schedule_rest"])
        self.assertEqual(self.build(history=[])["predictions"][0]["model_rows"],[])
        self.assertEqual(self.build(snap={})["predictions"][0]["validation"]["status"],"UNAVAILABLE")
    def test_original_immutable_and_grade(self):
        a=self.build()
        final=dict(self.game,home_score=90,away_score=100)
        b=self.build(games=[],history=self.history+[final],now=self.now+pd.Timedelta(days=1),previous=a)
        self.assertEqual(len(b["ledger"]),1)
        for name in ("prediction_utc","raw_home_probability","start_utc"):
            self.assertEqual(b["ledger"][0][name],a["ledger"][0][name])
        self.assertEqual(b["ledger"][0]["result"],"INCORRECT")
        self.assertEqual(b["ledger"][0]["error_review"],"REVIEW_REQUIRED_NO_CAUSAL_ATTRIBUTION")
        self.assertEqual(b["performance"]["NBA/ELO_SHRUNK"]["graded"],1)
        self.assertIsNotNone(b["performance"]["NBA/ELO_SHRUNK"]["brier"])
    def test_stale_and_mismatch(self):
        stale={"games":[dict(self.snapshot["games"][0],event_details={"pregame_context":dict(self.context,start_utc="2026-12-17T00:30:00Z")})]}
        self.assertEqual(self.build(snap=stale)["predictions"][0]["validation"]["status"],"UNAVAILABLE")
        a=self.build()
        final=dict(self.game,date=self.game["date"]+pd.Timedelta(hours=1),home_score=100,away_score=90)
        b=self.build(games=[],history=self.history+[final],now=self.now+pd.Timedelta(days=1),previous=a)
        self.assertEqual(b["ledger"][0]["result"],"VOID_IDENTITY_OR_SCHEDULE_CHANGED")
    def test_shadow_comparison_and_calibration_gate(self):
        shadow=[dict(sport="NBA",event_id="future",home="Alpha",away="Beta",
            start_utc=self.game["date"].isoformat(),prediction_utc=self.now.isoformat(),
            model="ADAPTIVE",raw_home_probability=.4)]
        r=self.build(shadow=shadow)["predictions"][0]
        self.assertEqual(r["research_winner"],"Beta")
        self.assertEqual(r["primary_challenger"],"ADAPTIVE")
        prior=[dict(sport="NBA",model="ADAPTIVE",version=VERSION,raw_home_probability=.72,
                    actual_home_win=i%2) for i in range(100)]
        self.assertEqual(calibration(prior[:99],"NBA","ADAPTIVE",.72)[0],None)
        self.assertEqual(calibration(prior,"NBA","ADAPTIVE",.72)[0],.5)
    def test_chronological_elo_no_future_leakage(self):
        forecasts=chronological_elo(self.history,self.now)
        self.assertNotIn(("NBA","0"),forecasts)
        self.assertIn(("NBA","3"),forecasts)
        modified=[dict(r,home_score=0,away_score=999) if int(r["event_id"])>=10 else r for r in self.history]
        other=chronological_elo(modified,self.now)
        self.assertEqual(forecasts[("NBA","10")],other[("NBA","10")])
    def test_correlation_bounds_no_independence(self):
        self.assertIsNone(joint_bounds([.2]))
        r=joint_bounds([.8,.7,.6])
        self.assertAlmostEqual(r["lower"],.1)
        self.assertEqual(r["upper"],.6)
        self.assertIsNone(r["joint_probability"])

if __name__=="__main__": unittest.main()
