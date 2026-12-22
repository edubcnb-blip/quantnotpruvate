import unittest
from collections import defaultdict
import pandas as pd
from audit_features import schedule_index, schedule_counts, features, live_features, training_examples
from audit_metrics import metrics, paired_interval
from shadow_research import team_features
from overnight_backtest import assess


class AuditTests(unittest.TestCase):
    def test_rest_separate_from_results(self):
        at = pd.Timestamp("2026-12-22T20:00Z")
        starts = [at-pd.Timedelta(hours=h) for h in (144,96,72,23)]
        rows = [(t,102,95,"home") for t in starts[:3]]
        self.assertEqual(team_features(rows,at,"home")[10],72)
        game = dict(home_id="a",away_id="b")
        f = features({"a":rows,"b":rows},game,at,{"a":starts,"b":starts})
        self.assertEqual(f[10],23)
        self.assertEqual(f[8],4)
        self.assertEqual(f[:8],team_features(rows,at,"home")[:8])

    def test_schedule_known_as_of_and_excludes_target(self):
        now = pd.Timestamp("2026-12-22T10:00Z")
        at = now+pd.Timedelta(hours=30)
        earlier = now+pd.Timedelta(hours=7)
        game = dict(home_id="a",away_id="b",date=earlier,schedule_observed_utc=now)
        future_observation = dict(game,date=at-pd.Timedelta(hours=2),schedule_observed_utc=now+pd.Timedelta(hours=1))
        s = schedule_index([], [game,game,dict(game,date=at),future_observation], now)
        self.assertEqual(schedule_counts(s["a"],at),(1,23.))

    def test_live_anchor_and_embargo(self):
        start = pd.Timestamp("2026-12-22T20:00Z")
        now = start-pd.Timedelta(hours=1)
        history = [dict(sport="NBA",date=start-pd.Timedelta(hours=h),home_id="a",
                        away_id="b",home_score=100 if h>23 else 999,away_score=90)
                   for h in (144,96,72,23)]
        game = dict(sport="NBA",date=start,home_id="a",away_id="b")
        f=live_features(history,[],game,now)
        self.assertEqual(f[10],23)
        self.assertEqual(f[8],4)
        self.assertEqual(f[1],10)
        self.assertEqual(f[11],3)

    def test_neutral_baseline_and_pair(self):
        rows = [dict(date=pd.Timestamp("2026-12-01T20:00Z")+pd.Timedelta(days=i),actual=i%2,
                     coin=.5,better=.8 if i%2 else .2) for i in range(15)]
        self.assertAlmostEqual(metrics(rows,"coin")["log_loss"],.69314718056)
        self.assertAlmostEqual(metrics(rows,"coin")["brier"],.25)
        self.assertLess(paired_interval(rows,"coin","better")["ci95"][1],0)
        self.assertIsNone(paired_interval(rows[:3],"coin","better")["ci95"])

    def test_candidate_matched_games(self):
        now = pd.Timestamp("2026-12-22T20:00Z")
        rows = [dict(sport="NBA",event_id=str(i),date=now-pd.Timedelta(days=110-i),
                     home_id="a",away_id="b",home_score=105 if i%2 else 90,away_score=98)
                for i in range(108)]
        report=assess(rows,now,schedule_candidate=True)["sports"]["NBA"]
        self.assertGreater(report["samples"],0)
        c=report["schedule_candidate"]
        self.assertEqual(c["metrics"]["ENSEMBLE"]["samples"],c["metrics"]["SCHEDULE_CANDIDATE_EQUAL"]["samples"])
        self.assertEqual(c["promotion"],"NOT_AUTHORIZED_BY_BACKTEST")
        self.assertAlmostEqual(report["matched_probability_scorecard"]["metrics"]["COIN_FLIP"]["log_loss"],.69314718056)


if __name__ == "__main__":
    unittest.main()
