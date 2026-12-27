import json
import unittest
import numpy as np
import pandas as pd
from ml_lab import (ARMS, BASELINE, assess, bandit_arm, semi_supervised)

NOW = pd.Timestamp("2026-12-27T05:00Z")

def fixture():
    return [dict(sport="NBA", event_id=str(i), date=NOW-pd.Timedelta(days=150-i),
                 home_id="a", away_id="b", home_score=105 if i%2 else 90,
                 away_score=98+(i%3)) for i in range(149)]

class MLLabTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = assess(fixture(), NOW, days=14)

    def test_four_branches_matched(self):
        report = self.report
        nba = report["sports"]["NBA"]
        self.assertEqual(report["mode"], "TRACK_ONLY")
        self.assertEqual(report["provider_requests"], 0)
        self.assertFalse(report["baseline_is_production_champion"])
        self.assertEqual(report["semi_supervised_label_source"], "SIMULATED_MASK_ONLY")
        self.assertGreater(nba["scored_games"], 0)
        for name, item in nba["comparisons"].items():
            self.assertGreater(item["candidate"]["samples"], 0, name)
            self.assertEqual(item["candidate"]["samples"], item["baseline"]["samples"])
            self.assertTrue(0 <= item["candidate"]["brier"] <= 1)
        self.assertEqual(nba["multioutput_ridge_score_regression"]["samples"], nba["scored_games"])
        for fold in nba["folds"]:
            self.assertLessEqual(pd.Timestamp(fold["train_latest_utc"]),
                                 pd.Timestamp(fold["start_utc"])-pd.Timedelta(hours=24))
            self.assertEqual(sum(fold["unsupervised"]["cluster_counts"].values()), fold["test_games"])
        json.dumps(report, allow_nan=False)

    def test_calibrated_blend_and_intervals(self):
        nba = self.report["sports"]["NBA"]
        for name in ("OOF_BLEND", "CALIBRATED_BLEND"):
            self.assertGreater(nba["comparisons"][name]["candidate"]["samples"], 0)
        interval = nba["total_interval_80"]
        self.assertGreater(interval["samples"], 0)
        self.assertTrue(0 <= interval["coverage"] <= 1)
        self.assertGreaterEqual(interval["mean_width"], 0)

    def test_future_outcome_cannot_change_report(self):
        later = dict(fixture()[0], date=NOW+pd.Timedelta(hours=5),
                     home_score=10000, away_score=0)
        self.assertEqual(self.report, assess(fixture()+[later], NOW, days=14))

    def test_missing_data_no_default_predictions(self):
        r = assess([], NOW)
        self.assertTrue(all(s["status"]=="INSUFFICIENT_HISTORY" and s["scored_games"]==0
                            for s in r["sports"].values()))

    def test_bandit_ignores_unobserved_rewards(self):
        prior = [dict(date=NOW, bandit_arm=ARMS[1], BANDIT_REPLAY=1., actual=1) for _ in range(100)]
        cutoff = NOW-pd.Timedelta(hours=24)
        self.assertEqual(bandit_arm([], cutoff, np.random.default_rng(42)),
                         bandit_arm(prior, cutoff, np.random.default_rng(42)))
        self.assertEqual(bandit_arm(prior, NOW, np.random.default_rng(42)), ARMS[1])

    def test_semi_requires_two_known_classes(self):
        x = np.zeros((4,2))
        self.assertEqual(semi_supervised(x, [-1,0,0,-1], x), ({},0))

if __name__ == "__main__":
    unittest.main()
