from datetime import datetime, timedelta, timezone
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_ops import Reader, audit, context, main, Memory, MAX_ATTEMPTS

NOW = datetime(2026, 12, 23, 17, 0, tzinfo=timezone.utc)
START = NOW + timedelta(hours=3)
PRED = NOW - timedelta(minutes=10)


def fixture(root):
    def ts(t):
        return t.isoformat()
    row = {"sport": "NBA", "event_id": "42", "start_utc": ts(START),
           "prediction_utc": ts(PRED), "home": "Home", "away": "Away", "home_id": "1", "away_id": "2",
           "mode": "TRACK_ONLY", "status": "RESEARCH_FORECAST", "predicted_winner": "Home",
           "raw_home_probability": .7, "raw_away_probability": .3, "model_sha256": "hash", "locked": False}
    sports = {"mode": "TRACK_ONLY", "updated_utc": ts(NOW), "feeds": {
        s: {"status": "CONNECTED"} for s in ("NBA", "NHL", "NFL", "NCAAB", "NCAAF")},
        "games": [{"sport": "NBA", "id": "42", "start": ts(START), "teams": {
            "home": {"id": "1", "name": "Home"}, "away": {"id": "2", "name": "Away"}}}]}
    outcomes = {"mode": "TRACK_ONLY", "generated_utc": ts(NOW), "prediction_count": 1,
                "predictions": [row], "lock_policy": 1, "pick_ledger": {}, "locked_results": []}
    total = {**row, "market": "totals", "selection": "OVER", "line": 200, "projected_total": 206}
    totals = {"mode": "TRACK_ONLY", "generated_utc": ts(NOW), "prediction_count": 2,
              "predictions": [total, {**total, "market": "totals_h1"}]}
    return {"sports.json": sports, "outcome_predictions.json": outcomes, "model_predictions.json": totals}


class OpsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "public").mkdir()
        self.files = fixture(self.root)

    def write(self):
        for name, data in self.files.items():
            (self.root / "public" / name).write_text(json.dumps(data))

    def check(self):
        self.write()
        return audit(self.root, NOW)

    def codes(self, result):
        return {x["code"] for x in result["findings"]}

    def test_clean_and_immutable(self):
        report = self.check()
        self.assertEqual(report["status"], "OK")
        before = {p.name:p.read_bytes() for p in (self.root/"public").iterdir()}
        audit(self.root,NOW)
        self.assertEqual(before, {p.name:p.read_bytes() for p in (self.root/"public").iterdir()})
        self.assertEqual((report["provider_calls"],report["llm_calls"],report["read_attempts"]),(0,0,3))

    def test_stale_and_future(self):
        self.files["sports.json"]["updated_utc"] = (NOW-timedelta(hours=1)).isoformat()
        self.files["model_predictions.json"]["generated_utc"] = (NOW+timedelta(hours=1)).isoformat()
        self.assertTrue({"STALE_SNAPSHOT","FUTURE_SNAPSHOT"} <= self.codes(self.check()))

    def test_malformed_json_missing(self):
        self.write()
        (self.root/"public"/"sports.json").write_text("{")
        (self.root/"public"/"model_predictions.json").unlink()
        self.assertTrue({"INVALID_JSON","MISSING"} <= self.codes(audit(self.root,NOW)))

    def test_invalid_rows(self):
        self.files["sports.json"]["games"] = {}
        self.assertIn("INVALID_ROWS", self.codes(self.check()))

    def test_invalid_event_types(self):
        self.files["sports.json"]["games"].append([])
        self.files["outcome_predictions.json"]["predictions"].append({"sport":[]})
        self.assertTrue({"INVALID_EVENT", "INVALID_EVENT_IDENTITY"} <= self.codes(self.check()))

    def test_invalid_participant_evidence_only_safe_id(self):
        g = self.files["sports.json"]["games"][0]
        g["teams"]["home"]["id"] = g["teams"]["away"]["id"]
        result = self.check()
        finding = next(x for x in result["findings"] if x["code"] == "DUPLICATE_PARTICIPANT_ID")
        self.assertEqual(finding["sample_event_ids"], ["NBA/42"])
        g["id"] = "https://secret.example/?key=test"
        result = self.check()
        finding = next(x for x in result["findings"] if x["code"] == "DUPLICATE_PARTICIPANT_ID")
        self.assertNotIn("sample_event_ids", finding)

    def test_placeholder_schedule_is_not_a_real_forecast(self):
        g=self.files["sports.json"]["games"][0]
        g.update(status="Scheduled")
        g["teams"]["away"]={"id":"-1","name":"TBD"}
        result=self.check()
        self.assertIn("SCHEDULED_PARTICIPANTS_UNRESOLVED", self.codes(result))
        self.assertIn("FORECAST_FOR_UNRESOLVED_EVENT",self.codes(result))
        self.files["outcome_predictions.json"].update(predictions=[],prediction_count=0)
        self.files["model_predictions.json"].update(predictions=[],prediction_count=0)
        self.assertEqual(self.check()["status"],"DEGRADED")

    def test_duplicate_event_and_wrong_sides(self):
        self.files["sports.json"]["games"].append(copy.deepcopy(self.files["sports.json"]["games"][0]))
        r = self.files["outcome_predictions.json"]["predictions"][0]
        r["home_id"],r["away_id"] = "2","1"
        self.assertTrue({"DUPLICATE_EVENT","SCHEDULE_IDENTITY_MISMATCH"} <= self.codes(self.check()))

    def test_legitimate_multiple_markets_but_conflicting_duplicates(self):
        self.assertEqual(self.check()["errors"],0)
        self.files["model_predictions.json"]["predictions"].append(self.files["model_predictions.json"]["predictions"][0])
        self.assertIn("DUPLICATE_FORECAST",self.codes(self.check()))

    def test_missing_cross_source_not_mismatch(self):
        self.files["sports.json"]["games"] = []
        self.assertNotIn("SCHEDULE_IDENTITY_MISMATCH",self.codes(self.check()))

    def test_team_ids_allow_name_aliases(self):
        self.files["sports.json"]["games"][0]["teams"]["home"]["name"]="Alternate"
        self.assertNotIn("SCHEDULE_IDENTITY_MISMATCH",self.codes(self.check()))

    def test_post_start_and_probability_and_line(self):
        r = self.files["outcome_predictions.json"]["predictions"][0]
        r["prediction_utc"] = START.isoformat()
        r["raw_home_probability"] = 1.2
        self.files["model_predictions.json"]["predictions"][0]["line"] = None
        self.assertTrue({"INVALID_FORECAST_TIMING","INVALID_PROBABILITY","TOTAL_WITHOUT_LINE"} <= self.codes(self.check()))

    def test_winner_consistency(self):
        self.files["outcome_predictions.json"]["predictions"][0]["predicted_winner"]="Away"
        self.assertIn("WINNER_PROBABILITY_MISMATCH",self.codes(self.check()))

    def lock(self):
        o = self.files["outcome_predictions.json"]
        r = o["predictions"][0]
        cutoff = NOW
        locked_start = NOW + timedelta(hours=1)
        r["start_utc"] = locked_start.isoformat()
        self.files["sports.json"]["games"][0]["start"] = locked_start.isoformat()
        for total in self.files["model_predictions.json"]["predictions"]:
            total["start_utc"] = locked_start.isoformat()
        r.update(locked=True, cutoff_utc=cutoff.isoformat(), observed_utc=PRED.isoformat(),
                 lock_confirmed_utc=cutoff.isoformat())
        o["pick_ledger"] = {f"NBA/42/{locked_start.isoformat()}":copy.deepcopy(r)}
        o["locked_results"] = [copy.deepcopy(r)]
        return o,r

    def test_genuine_lock(self):
        self.lock()
        self.assertEqual(self.check()["errors"],0)

    def early_lock(self, **overrides):
        o, r = self.lock()
        values = dict(
            lock_confirmed_utc=(NOW-timedelta(minutes=5)).isoformat(),
            effective_cutoff_utc=NOW.isoformat(),
            lock_confirmation_status="ON_TIME",
            seal_reason="PRE_CUTOFF_PERSISTED_CANDIDATE",
            precutoff_observation_verified=True,
            publication_verified=False,
        )
        values.update(overrides)
        for row in (r, *o["pick_ledger"].values(), *o["locked_results"]):
            row.update(values)

    def test_valid_early_confirmation_remains_unpublished(self):
        self.early_lock()
        before = copy.deepcopy(self.files)
        report = self.check()
        self.assertNotIn("INVALID_CONFIRMATION", self.codes(report))
        self.assertEqual(report["errors"], 0)
        self.assertEqual(self.files, before)
        self.assertIs(self.files["outcome_predictions.json"]["locked_results"][0]["publication_verified"], False)

    def test_invalid_early_confirmations(self):
        cases = (
            {"seal_reason":"CUTOFF_FINALIZATION"},
            {"lock_confirmation_status":"LATE"},
            {"precutoff_observation_verified":False},
            {"effective_cutoff_utc":(NOW+timedelta(minutes=1)).isoformat()},
            {"lock_confirmed_utc":(NOW-timedelta(minutes=16)).isoformat(),
             "observed_utc":(NOW-timedelta(minutes=20)).isoformat(),
             "prediction_utc":(NOW-timedelta(minutes=21)).isoformat()},
            {"observed_utc":(NOW-timedelta(minutes=1)).isoformat()},
            {"observed_utc":(NOW-timedelta(minutes=36)).isoformat(),
             "prediction_utc":(NOW-timedelta(minutes=37)).isoformat()},
            {"raw_home_probability":.3,"raw_away_probability":.7},
        )
        for changes in cases:
            with self.subTest(changes=changes):
                self.files = fixture(self.root)
                self.early_lock(**changes)
                self.assertIn("INVALID_CONFIRMATION", self.codes(self.check()))

    def test_legacy_confirmation_and_cutoff_are_not_certified(self):
        o,r = self.lock()
        for v in [r, *o["pick_ledger"].values(),*o["locked_results"]]:
            v["cutoff_utc"]=(NOW+timedelta(minutes=30)).isoformat()
            v.pop("lock_confirmed_utc")
        result=self.check()
        self.assertEqual(result["errors"],0)
        self.assertTrue({"CONFIRMATION_UNRECORDED","LEGACY_30_MINUTE_CUTOFF"} <= self.codes(result))

    def test_outcome_count_excludes_unavailable_forecast(self):
        o = self.files["outcome_predictions.json"]
        r = {**o["predictions"][0],"event_id":"43","status":"NO_LOCK","predicted_winner":None}
        o["predictions"].append(r)
        self.assertNotIn("COUNT_MISMATCH",self.codes(self.check()))

    def test_changed_lock(self):
        o,r = self.lock()
        r["predicted_winner"]="Away"
        self.assertIn("LOCKED_FORECAST_DIFFERS",self.codes(self.check()))

    def test_late_lock_and_missing_results(self):
        o,r = self.lock()
        locked = next(iter(o["pick_ledger"].values()))
        locked["lock_confirmed_utc"]=(NOW+timedelta(seconds=1)).isoformat()
        o["locked_results"]=[]
        self.assertTrue({"LATE_CONFIRMATION","LOCKED_RESULT_MISSING"} <= self.codes(self.check()))

    def test_all_feeds_failed(self):
        self.files["sports.json"]["feeds"]={}
        self.assertIn("ALL_FEEDS_UNAVAILABLE", self.codes(self.check()))

    def test_retry_bound(self):
        reader=Reader(self.root,sleeper=lambda _:None)
        with patch("pathlib.Path.open",side_effect=PermissionError("secret")):
            data,digest,err=reader.load("sports.json")
        self.assertEqual((data,digest,err,reader.attempts),(None,None,"READ_ERROR",MAX_ATTEMPTS))

    def test_memory_dedup_context_limits_and_search(self):
        self.files["sports.json"]["updated_utc"]=(NOW-timedelta(hours=2)).isoformat()
        report=self.check()
        db=Memory(self.root/"state.sqlite3")
        db.record(report);db.record(report)
        self.assertEqual(len(db.recent()),1)
        self.assertEqual(db.search("STALE_SNAPSHOT"),[report])
        self.assertEqual(db.search("' OR 1=1; --"),[])
        self.assertEqual(len(db.search("missing")),0)
        for budget in (256,500,4000):
            value=context(db,"",budget)
            self.assertLessEqual(len(json.dumps(value,ensure_ascii=True,separators=(",",":")).encode()),budget)

    def test_cli_strict_and_no_record(self):
        self.files["sports.json"]["games"]=[{}]
        self.write()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            status=main(["--root", str(self.root), "audit", "--now", NOW.isoformat(),"--strict","--no-record"])
        self.assertEqual(status,2)
        self.assertEqual(json.loads(output.getvalue())["status"],"BLOCKED")
        self.assertFalse((self.root/"backend_state").exists())


if __name__ == "__main__":
    unittest.main()
