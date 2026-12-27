import unittest
from agent05_market_baseline import predict, replay

def row():
    return dict(sport="NBA", event_id="synthetic-1", home_id="h", away_id="a", book="synthetic", quote_utc="2026-01-01T10:00:00Z", decision_utc="2026-01-01T11:00:00Z", start_utc="2026-01-01T12:00:00Z", final_utc="2026-01-01T15:00:00Z", home_decimal=1.5, away_decimal=3.0, final_home_id="h", final_away_id="a", home_win=1)

class BenchmarkTests(unittest.TestCase):
    def test_probability(self):
        self.assertAlmostEqual(predict(row()), 2/3)
    def test_metrics(self):
        r = replay([row()])
        self.assertEqual(r["accuracy"], 1)
        self.assertAlmostEqual(r["brier"], 1/9)
    def test_duplicate(self):
        with self.assertRaises(ValueError): replay([row(), row()])
    def test_late_quote(self):
        r = row(); r["quote_utc"] = r["start_utc"]
        with self.assertRaises(ValueError): predict(r)
    def test_wrong_final(self):
        r = row(); r["final_home_id"] = "other"
        with self.assertRaises(ValueError): replay([r])
    def test_invalid_price(self):
        r = row(); r["home_decimal"] = float("nan")
        with self.assertRaises(ValueError): predict(r)
    def test_empty(self):
        self.assertIsNone(replay([])["accuracy"])

if __name__ == "__main__":
    unittest.main()
