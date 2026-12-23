"""2026-12-23 audit defects, isolated fixtures: no network or paid calls."""
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock
import pandas as pd
from adaptive_v4 import score
from outcome_engine import evaluate
from totals_engine import make_predictions, matching_event
from results_ledger import compare_totals
from historical_results import publish_history
from odds_quota import QuotaSession
from pick_locks import apply_locks
from test_totals_engine import game,history,NOW
from test_outcome_engine import forecast,records,GAME
from test_pick_locks import row as lock_row

class AuditRegressionTests(unittest.TestCase):
    def test_duplicate_games_cannot_pass(self):
        rows=[]
        for i in range(20):
            date=datetime(2026,11,1,tzinfo=timezone.utc)+timedelta(days=i)
            r=dict(sport="NBA",event_id=str(i),start_utc=date.isoformat(),grade="GRADED",actual=1,model_set="A",champion_sha="master",champion=.2,adaptive=.9,equal=.9)
            rows.extend(dict(r) for _ in range(10))
        result=score(rows)["NBA"]
        self.assertEqual(result["graded_champion"],20)
        self.assertEqual(result["duplicate_rows"],180)
        self.assertFalse(result["cohorts"][0]["eligible_for_review"])
        conflict=dict(rows[0],adaptive=.1)
        result=score(rows+[conflict])["NBA"]
        self.assertEqual(result["conflicting_events"],1)
        self.assertFalse(result["cohorts"][0]["eligible_for_review"])

    def test_ungraded_captures_remain_in_coverage_denominator(self):
        rows=[]
        for i in range(220):
            date=datetime(2026,11,1,tzinfo=timezone.utc)+timedelta(days=i//10)
            rows.append(dict(sport="NBA",event_id=str(i),start_utc=date.isoformat(),grade="GRADED",actual=1,model_set="A",champion_sha="master",champion=.2,adaptive=.9,equal=.9))
        pending=[dict(sport="NBA",event_id="pending"+str(i),start_utc=rows[i]["start_utc"],grade="PENDING",champion_sha="master") for i in range(100)]
        result=score(rows+pending)["NBA"]["cohorts"][0]
        self.assertLess(result["coverage"],.9)
        self.assertFalse(result["eligible_for_review"])

    def test_rescheduled_winner_quarantined(self):
        r=forecast()
        final=dict(records()[0],event_id=GAME["event_id"],date=GAME["date"]+pd.Timedelta(days=1),home_score=105)
        result=evaluate([r],[final],GAME["date"]+pd.Timedelta(days=2))[0]
        self.assertEqual(result["result"],"PENDING")
        self.assertEqual(result["grading_reason"],"FINAL_SCHEDULE_IDENTITY_UNVERIFIED")
        final["date"]=GAME["date"]
        self.assertTrue(evaluate([r],[final],GAME["date"]+pd.Timedelta(days=2))[0]["final_identity_verified"])

    def test_wrong_team_and_schedule_total_results(self):
        start=NOW-timedelta(days=1)
        r=dict(sport="NBA",event_id="1",start_utc=start.isoformat(),prediction_utc=(start-timedelta(hours=2)).isoformat(),home="Home",away="Away",home_id="H",away_id="A",market="totals",projected_total=200,line=190,selection="OVER",status="RESEARCH_LEAN",model_version="v1")
        g=dict(sport="NBA",event_id="1",date=start.isoformat(),home="Other",away="Away",home_id="X",away_id="A",home_score=100,away_score=100,totals_h1=100)
        self.assertFalse(matching_event(r,g))
        self.assertEqual(compare_totals([r],[g],NOW)[0]["ou_result"],"PENDING")
        good=dict(g,home="Home",home_id="H")
        self.assertEqual(compare_totals([r],[good],NOW)[0]["ou_result"],"WIN")
        self.assertEqual(compare_totals([r],[dict(good,date=(start+timedelta(hours=2)).isoformat())],NOW)[0]["ou_result"],"PENDING")
        with tempfile.TemporaryDirectory() as d:
            segment=dict(r,market="totals_h1",line=90,projected_total=100)
            report=publish_history([g],[segment],NOW,Path(d))
            self.assertEqual(report["segments"][0]["result"],"PENDING")
            report=publish_history([good],[],NOW,Path(d))
            self.assertEqual(report["segments"][0]["result"],"WIN")
        # A later call with a different identity must not populate an original projection.
        first=dict(r,selection=None,line=None)
        later=dict(r,home_id="X",home="Other",prediction_utc=(start-timedelta(hours=1)).isoformat())
        self.assertIsNone(compare_totals([first,later],[good],NOW)[0]["selection"])

    def test_stale_provider_quote_and_unknown_timestamp(self):
        stale=dict(market="totals",line=90.5,source="The Odds API",updated_utc=(NOW-timedelta(hours=10)).isoformat())
        fresh=dict(market="totals",line=100.5,source="ESPN scoreboard",observed_utc=NOW.isoformat())
        rows=make_predictions([game("NBA",total_markets=[fresh,stale])],history("NBA",{"totals":100}),NOW)
        self.assertEqual(rows[0]["line"],100.5)
        self.assertEqual(rows[0]["line_updated_utc"],NOW.isoformat())
        for bad in (stale,dict(stale,updated_utc=None),dict(stale,updated_utc=(NOW+timedelta(minutes=1)).isoformat())):
            r=make_predictions([game("NBA",total_markets=[bad])],history("NBA",{"totals":100}),NOW)[0]
            self.assertIsNone(r["selection"])
            self.assertEqual(r["status"],"LINE_UNAVAILABLE")

    def test_quota_et_boundary_and_corrupt_cache(self):
        now=datetime(2026,12,24,1,tzinfo=timezone.utc)
        session=Mock()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for bucket in ("props","totals"):
                guard=QuotaSession(session,bucket,root=root,now=now)
                self.assertEqual(guard.day,"2026-12-23")
            (root/"odds_totals_cache.json").write_text(json.dumps({"day":"2026-12-23","spent":0,"cache":{"bad":{}}}))
            guard=QuotaSession(session,"totals",root=root,now=now)
            self.assertEqual(guard.get("https://fixture.invalid/odds",params={"markets":"totals"}).status_code,460)
            session.get.assert_not_called()
            guard.save()
            guard=QuotaSession(session,"totals",root=root,now=now+timedelta(hours=5))
            self.assertEqual(guard.state["spent"],0)

    def test_lock_provenance_does_not_backdate_confirmation(self):
        payload={"predictions":[lock_row("22:50",.6)],"results":[]}
        apply_locks({},payload,"2026-12-17T22:50:00Z")
        later={"predictions":[lock_row("23:05",.4)],"results":[]}
        apply_locks(payload,later,"2026-12-17T23:05:00Z")
        locked=later["locked_results"][0]
        self.assertEqual(locked["predicted_winner"],"Bruins")
        self.assertTrue(locked["precutoff_observation_verified"])
        self.assertEqual(locked["effective_cutoff_utc"],"2026-12-17T23:00:00+00:00")
        self.assertEqual(locked["lock_confirmed_utc"],"2026-12-17T23:05:00+00:00")
        self.assertEqual(locked["lock_confirmation_status"],"LATE")
