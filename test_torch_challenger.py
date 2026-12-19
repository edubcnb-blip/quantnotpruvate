import importlib.util
import unittest
import numpy as np
from torch_challenger import fit, predict, MIN_GAMES, calibrate, gated_weight, fit_regularized


class TorchChallengerTest(unittest.TestCase):
    def test_insufficient_history_no_prediction(self):
        self.assertIsNone(fit([[0, 1]] * 10, [0, 1] * 5))
        self.assertIsNone(fit([[0, 1]] * 100, [1] * 100))

    def test_calibration_and_gate(self):
        rows = [{"actual": i%2, "TORCH_MLP": .85 if i%2 else .15,
                 "ADAPTIVE": .5, "TORCH_CALIBRATED": .8 if i%2 else .2} for i in range(100)]
        self.assertIsNone(calibrate(rows[:10], [.2,.8]))
        self.assertEqual(gated_weight(rows[:30]), 0.)
        self.assertEqual(gated_weight(rows), .2)
        cal = calibrate(rows, [.2,.8])
        self.assertTrue(0 < cal[0] < cal[1] < 1)
        bad = [dict(r, TORCH_CALIBRATED=1-r["TORCH_CALIBRATED"]) for r in rows]
        self.assertEqual(gated_weight(bad), 0.)

    @unittest.skipUnless(importlib.util.find_spec("torch"), "Torch optional")
    def test_fit_predict_repeatable(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(160, 6))
        y = (x[:, 0] > 0).astype(int)
        a = predict(fit(x[:120], y[:120]), x[120:])
        b = predict(fit(x[:120], y[:120]), x[120:])
        self.assertTrue(np.allclose(a, b))
        self.assertTrue(np.isfinite(a).all())
        self.assertTrue(((a >= 0) & (a <= 1)).all())
        self.assertGreater(np.mean((a > .5) == y[120:]), .65)
        with self.assertRaises(ValueError):
            predict(fit(x[:120], y[:120]), [[float("nan")] * 6])

    @unittest.skipUnless(importlib.util.find_spec("torch"), "Torch optional")
    def test_regularized_past_only(self):
        import pandas as pd
        rng = np.random.default_rng(44)
        x = rng.normal(size=(200, 6))
        y = (x[:, 0] > 0).astype(int)
        dates = pd.date_range("2025-01-01", periods=200, freq="D", tz="UTC")
        self.assertIsNone(fit_regularized(x[:100], y[:100], dates[:100]))
        model, audit = fit_regularized(x[:180], y[:180], dates[:180])
        self.assertGreaterEqual(pd.Timestamp(audit["validation_start"]) -
                                pd.Timestamp(audit["training_end"]), pd.Timedelta(days=1))
        self.assertTrue(np.isfinite(predict(model, x[180:])).all())
        self.assertLessEqual(audit["selected_epoch"], 60)
        self.assertTrue(np.allclose(predict(model, x[180:]),
                                    predict(fit_regularized(x[:180], y[:180], dates[:180])[0], x[180:])))

    @unittest.skipUnless(importlib.util.find_spec("torch"), "Torch optional")
    def test_matched_backtest(self):
        import pandas as pd
        from overnight_backtest import assess
        now = pd.Timestamp("2026-12-18T20:00:00Z")
        history = [dict(sport="NBA",event_id=str(i),date=now-pd.Timedelta(days=160-i),
                        home_id="a",away_id="b",home_score=105 if i%2 else 90,away_score=98)
                   for i in range(158)]
        base = assess(history, now)
        added = assess(history, now, include_torch=True)
        a, b = base["sports"]["NBA"], added["sports"]["NBA"]
        self.assertEqual(a["metrics"], b["metrics"])
        self.assertEqual(a["next_weights"], b["next_weights"])
        c = b["torch_challenger"]
        self.assertGreater(c["samples"], 0)
        self.assertIn("TORCH_MLP", c["brier"])
        self.assertIn("ADAPTIVE", c["brier"])
        self.assertIn("ADAPTIVE_TORCH_20", c["brier"])
        self.assertAlmostEqual(c["brier_delta_vs_adaptive"], c["brier"]["ADAPTIVE_TORCH_20"] - c["brier"]["ADAPTIVE"])
        self.assertTrue(np.isfinite(c["log_loss"]["ADAPTIVE_TORCH_20"]))
        self.assertEqual(added["sports"]["NFL"]["torch_challenger"]["samples"], 0)
        self.assertGreater(b["torch_regularized"]["samples"], 0)
        self.assertIn("ADAPTIVE_TORCH_REG_20", b["torch_regularized"]["brier"])


if __name__ == "__main__":
    unittest.main()

