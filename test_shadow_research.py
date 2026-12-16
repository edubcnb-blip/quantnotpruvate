import tempfile
import unittest
from datetime import timedelta
import pandas as pd
from shadow_research import run_models, training_data
from outcome_engine import history_frame

class ShadowTest(unittest.TestCase):
    def setUp(self):
        self.now = pd.Timestamp("2026-12-16T20:00:00Z")
        self.history = [
            dict(sport="NBA", event_id=str(i), date=self.now-timedelta(days=90-i),
                 home_id="a", away_id="b", home_score=102 if i%2 else 89, away_score=95)
            for i in range(80)]
        self.game = dict(sport="NBA", event_id="future", home_id="a", away_id="b",
                         home="Alpha", away="Beta", date=self.now+timedelta(days=1))

    def test_three_forecast_models_and_grading(self):
        with tempfile.TemporaryDirectory() as path:
            r=run_models([self.game], self.history, self.now, path)
            self.assertEqual(r["forecast_rows"], 3)
            self.assertEqual(r["sports"]["NBA"]["models_fitted"], 2)
            g=dict(self.game, home_score=101, away_score=99)
            r=run_models([], self.history+[g], self.now+timedelta(days=3), path)
            self.assertEqual(r["ledger_rows"], 3)
            self.assertTrue(all(v["graded"]==1 for v in r["performance"].values()))

    def test_embargo_and_future_data(self):
        rows=history_frame(self.history+[dict(self.history[0], event_id="late",
            date=self.now+timedelta(days=1))]).to_dict("records")
        teams, x, y=training_data(rows, self.now)
        self.assertEqual(len(teams["a"]),80)
        self.assertEqual(len(x),len(y))
        self.assertGreater(len(x),40)

    def test_unavailable_no_default(self):
        with tempfile.TemporaryDirectory() as path:
            r=run_models([self.game], [], self.now, path)
            self.assertEqual(r["forecast_rows"],0)
            self.assertEqual(r["sports"]["NBA"]["matchups_unavailable"],1)

class PlayerShadowTest(unittest.TestCase):
    def test_recent_projection_is_chronological(self):
        from player_shadow import project
        now=pd.Timestamp("2026-12-16T20:00:00Z")
        rows=[dict(date=(now-timedelta(days=i+1)).isoformat(),event_id=str(i),
                   minutes=30,points=20+i,completed=True) for i in range(8)]
        rows.append(dict(date=now.isoformat(),event_id="future",minutes=30,points=999,completed=True))
        p=project("player_points",rows,now.isoformat())
        self.assertEqual(p["rolling_4"],21.5)
        self.assertEqual(p["sample_20"],8)
        self.assertIsNone(project("player_points",rows[:2],now.isoformat()))

if __name__ == "__main__":
    unittest.main()
