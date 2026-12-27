import math
import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from outcome_engine import (FEATURES, forecast_games, load_archive, first_pregame_forecasts,
                            evaluate, summarize, publish_outcomes, PRIMARY)

NOW = pd.Timestamp("2026-12-16T12:00Z")
GAME = {"sport": "NBA", "event_id": "upcoming", "date": NOW+pd.Timedelta(hours=4),
        "home": "Home", "away": "Away", "home_id": "H", "away_id": "A"}


class Model:
    classes_ = [0, 1]

    def __init__(self, p=.7):
        self.p = p
        self.last_x = None

    def predict_proba(self, x):
        self.last_x = x
        return np.array([[1-self.p, self.p]])


def records():
    rows = [{"sport": "NBA", "event_id": str(i), "date": NOW-pd.Timedelta(days=i+2),
             "home_id": "H", "away_id": "A", "home_score": 100, "away_score": 80}
            for i in range(3)]
    return rows


def forecast(model=None, rows=None, games=None, archive=True, model_date=None):
    model = model or Model()
    return forecast_games(games if games is not None else [GAME],
                          rows if rows is not None else records(), NOW,
                          {"NBA_LR": {"model": model}} if archive else {},
                          model_date if model_date is not None else NOW-pd.Timedelta(days=10), "abc")[0]


class OutcomeTests(unittest.TestCase):
    def test_forecast_and_embargo(self):
        m = Model()
        recent = dict(records()[0], event_id="recent", date=NOW-pd.Timedelta(hours=3), home_score=0)
        future = dict(records()[0], event_id="future", date=NOW+pd.Timedelta(days=1), home_score=0)
        r = forecast(m, records()+[recent, future])
        self.assertEqual(r["home_sample"], 3)
        self.assertEqual(list(m.last_x.columns), list(FEATURES))
        self.assertEqual(r["predicted_winner"], "Home")
        self.assertFalse(r["calibrated"])
        self.assertEqual(r["status"], "RESEARCH_FORECAST")

    def test_missing_states(self):
        self.assertEqual(forecast(archive=False)["reason"], "MODEL_UNAVAILABLE")
        self.assertEqual(forecast(rows=[])["reason"], "INSUFFICIENT_TEAM_HISTORY")
        self.assertEqual(forecast(model_date=NOW)["reason"], "MODEL_SOURCE_DATE_NOT_PAST")
        self.assertEqual(forecast(Model(float("nan")))["reason"], "MODEL_INFERENCE_FAILED")

    def test_no_winner_at_even_model_probability(self):
        self.assertIsNone(forecast(Model(.5))["predicted_winner"])

    def test_immutable_first_pregame(self):
        original = forecast()
        revision = dict(original, prediction_utc=(NOW+pd.Timedelta(minutes=1)).isoformat(),
                        predicted_winner="Away", raw_home_probability=.2)
        late = dict(original, prediction_utc=(NOW+pd.Timedelta(hours=5)).isoformat())
        self.assertEqual(first_pregame_forecasts([revision, original, late]), [original])

    def test_grade_correct_pending_tie_and_brier(self):
        r = forecast()
        final = dict(records()[0], event_id=GAME["event_id"], date=GAME["date"],
                     home_score=105, away_score=103)
        later = NOW+pd.Timedelta(days=1)
        graded = evaluate([r], [final], later)
        self.assertEqual(graded[0]["result"], "CORRECT")
        self.assertAlmostEqual(graded[0]["brier"], .09)
        self.assertEqual(summarize(graded)["overall"]["accuracy"], 1)
        self.assertEqual(evaluate([r], [], later)[0]["result"], "PENDING")
        tied = evaluate([r], [dict(final, away_score=105)], later)
        self.assertEqual(tied[0]["result"], "TIE")
        self.assertIsNone(summarize(tied)["overall"]["accuracy"])
        self.assertEqual(evaluate([r], [final], NOW)[0]["result"], "PENDING")

    def test_reversed_final_orientation_and_legacy_names(self):
        r = forecast()
        final = dict(records()[0], event_id=GAME["event_id"], date=GAME["date"],
                     home_id="A", away_id="H", home="Away", away="Home",
                     home_score=2, away_score=5)
        later = NOW+pd.Timedelta(days=1)
        for saved in (r, {k:v for k,v in r.items() if k not in ("home_id","away_id")}):
            grade = evaluate([saved], [final], later)[0]
            self.assertEqual((grade["result"], grade["actual_winner"]), ("CORRECT","Home"))
            self.assertEqual((grade["final_home_score"],grade["final_away_score"]), (5,2))
            self.assertEqual((grade["final_home_id"],grade["final_away_id"]), ("H","A"))
            self.assertAlmostEqual(grade["brier"], .09)
        wrong = dict(final, home_id="X")
        self.assertEqual(evaluate([r],[wrong],later)[0]["result"],"PENDING")
        legacy = {k:v for k,v in r.items() if k not in ("home_id","away_id")}
        unnamed = {k:v for k,v in final.items() if k not in ("home","away")}
        self.assertEqual(evaluate([legacy],[unnamed],later)[0]["result"],"PENDING")

    def test_schedule_dispute_preserves_grade_and_observation_chain(self):
        r = forecast()
        later = NOW+pd.Timedelta(days=1)
        final = dict(records()[0], event_id=GAME["event_id"], date=GAME["date"],
                     home_score=105, away_score=103)
        graded = evaluate([r], [final], later)[0]
        shifted = dict(final, date=GAME["date"]+pd.Timedelta(minutes=30))
        disputed = evaluate([graded], [shifted], later)[0]
        self.assertEqual(disputed["result"], "PENDING")
        self.assertEqual(disputed["previous_grade"]["result"], "CORRECT")
        self.assertEqual(disputed["start_utc"], r["start_utc"])
        self.assertEqual(disputed["raw_home_probability"], r["raw_home_probability"])
        evidence = disputed["final_identity_disputes"]
        self.assertEqual(evidence[0]["observed_final_start_utc"], shifted["date"].isoformat())
        self.assertEqual(evidence[0]["observed_home_id"], "H")
        self.assertEqual(evidence[0]["observed_utc"], later.isoformat())
        repeated = evaluate([disputed], [shifted], later+pd.Timedelta(minutes=5))[0]
        self.assertEqual(repeated["final_identity_disputes"], evidence)
        second = evaluate([repeated], [dict(shifted, date=shifted["date"]+pd.Timedelta(minutes=30))], later+pd.Timedelta(minutes=10))[0]
        self.assertEqual(len(second["final_identity_disputes"]), 2)
        restored = evaluate([second], [final], later+pd.Timedelta(minutes=15))[0]
        self.assertEqual(restored["result"], "CORRECT")
        self.assertEqual(restored["final_identity_disputes"], second["final_identity_disputes"])

    def test_publication_preserves_forecast_across_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/"outcome_predictions.json"
            with patch("outcome_engine.load_archive", return_value=({"NBA_LR": {"model": Model()}}, NOW-pd.Timedelta(days=10), "abc", [])):
                first = publish_outcomes([GAME], records(), NOW, "models.zip", target)
                self.assertEqual(len(first["results"]), 1)
                final = dict(records()[0], event_id=GAME["event_id"], date=GAME["date"], home_score=105)
                second = publish_outcomes([], records()+[final], NOW+pd.Timedelta(days=1), "models.zip", target)
                self.assertEqual(second["results"][0]["result"], "CORRECT")
                third = publish_outcomes([], [], NOW+pd.Timedelta(days=2), "models.zip", target)
                self.assertEqual(third["results"][0]["result"], "CORRECT")
                self.assertEqual(third["results"][0]["prediction_utc"], first["results"][0]["prediction_utc"])

    def test_repository_bundle_contract(self):
        models, cutoff, digest, diagnostics = load_archive(Path(__file__).with_name("models.zip"))
        self.assertEqual(len(models), 10, diagnostics)
        self.assertFalse(diagnostics)
        self.assertIsNotNone(cutoff)
        self.assertEqual(len(digest), 64)
        # Synthetic input only; validates inference contract, not model performance.
        now = cutoff + pd.Timedelta(days=10)
        history = [dict(sport=s,event_id=str(i),date=now-pd.Timedelta(days=i+2),
                        home_id="H",away_id="A",home_score=100,away_score=90)
                   for s in PRIMARY for i in range(3)]
        games = [dict(GAME,sport=s,date=now+pd.Timedelta(days=1)) for s in PRIMARY]
        output = forecast_games(games, history, now, models, cutoff, digest)
        self.assertEqual(len(output), 5)
        self.assertTrue(all(r["status"] == "RESEARCH_FORECAST" for r in output))

    def test_missing_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            models, cutoff, digest, diagnostics = load_archive(Path(tmp)/"missing.zip")
        self.assertEqual(models, {})
        self.assertIsNone(cutoff)
        self.assertIn("MODEL_ARCHIVE_MISSING", diagnostics)


if __name__ == "__main__":
    unittest.main()
