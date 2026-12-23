import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

from scheduler_health import diagnose, fetch_runs, sanitize_runs, URL, MAX_RESPONSE, NoRedirect

NOW = datetime(2026,12,23,23,5,tzinfo=timezone.utc)


def iso(age):
    return (NOW - timedelta(minutes=age)).isoformat()


def run(ident=1, age=120, event="schedule", status="completed", conclusion="success"):
    return {"id":ident,"head_branch":"main","event":event,"status":status,
            "conclusion":conclusion,"created_at":iso(age),
            "run_started_at":iso(age-1),"updated_at":iso(age-2)}


def audit(age=120):
    return {"audit":{"sources":{name:{"observed_utc":iso(age),"freshness":"STALE"}
                                for name in ("sports","totals","outcomes")}}}


def payload(*rows):
    return {"workflow_runs":list(rows)}


class SchedulerTests(unittest.TestCase):
    def test_stale_gap_and_success(self):
        result=diagnose(payload(run()),audit(),NOW)
        self.assertEqual(result["status"],"DEGRADED")
        self.assertIn("SCHEDULE_GAP",result["flags"])
        self.assertIn("STALE_CHECKOUT_NO_RECENT_BACKEND_RUN",result["flags"])
        self.assertNotIn("LATEST_COMPLETED_RUN_NOT_SUCCESSFUL",result["flags"])
        self.assertEqual(result["latest_successful_run"]["id"],1)
        self.assertEqual(result["paid_calls"],0)
        self.assertEqual(result["predictions_changed"],0)

    def test_fresh_and_on_schedule(self):
        result=diagnose(payload(run(age=10)),audit(8),NOW)
        self.assertEqual(result["status"],"OK")
        self.assertFalse(result["flags"])

    def test_recent_success_stale_checkout_is_not_failure(self):
        result=diagnose(payload(run(age=12)),audit(80),NOW,scope="PR_CHECKOUT")
        self.assertIn("RECENT_SUCCESS_WITH_STALE_CHECKOUT",result["flags"])
        self.assertNotIn("SCHEDULE_GAP",result["flags"])
        self.assertNotIn("LATEST_COMPLETED_RUN_NOT_SUCCESSFUL",result["flags"])
        self.assertEqual(result["snapshot_scope"],"PR_CHECKOUT")

    def test_manual_run_does_not_hide_scheduled_gap(self):
        result=diagnose(payload(run(2,10,"workflow_dispatch"),run(1,100)),audit(8),NOW)
        self.assertIn("SCHEDULE_GAP",result["flags"])
        self.assertEqual(result["latest_run"]["id"],2)
        self.assertEqual(result["latest_scheduled_run"]["id"],1)
        self.assertNotIn("CHECKOUT_SNAPSHOT_STALE",result["flags"])

    def test_failed_and_stalled(self):
        result=diagnose(payload(run(3,10,conclusion="failure"),run(2,35)),audit(80),NOW)
        self.assertIn("LATEST_COMPLETED_RUN_NOT_SUCCESSFUL",result["flags"])
        self.assertEqual(result["latest_successful_run"]["id"],2)
        result=diagnose(payload(run(1,60,status="in_progress",conclusion=None)),audit(),NOW)
        self.assertIn("BACKEND_ACTIVE_OVER_LIMIT",result["flags"])

    def test_active_not_failure(self):
        result=diagnose(payload(run(1,10,status="in_progress",conclusion=None)),audit(5),NOW)
        self.assertEqual(result["status"],"OK")
        self.assertEqual(result["flags"],["BACKEND_ACTIVE"])

    def test_unavailable_or_no_schedule_history(self):
        for p,error in [(None,"HTTP_403"),({},None),(payload(),None)]:
            result=diagnose(p,audit(),NOW,error=error)
            self.assertEqual(result["status"],"UNVERIFIED")
            self.assertNotIn("SCHEDULE_GAP",result["flags"])
        result=diagnose(payload(run(event="push",age=12)),audit(5),NOW)
        self.assertIn("SCHEDULE_HISTORY_NOT_IN_WINDOW",result["flags"])
        self.assertNotIn("SCHEDULE_GAP",result["flags"])

    def test_malformed_runs_and_untrusted_fields(self):
        malicious=run(2,10)
        malicious.update(head_branch="elsewhere",name="SECRET",html_url="https://bad.example")
        result=diagnose(payload(malicious,run(1,120)),audit(),NOW)
        self.assertEqual(result["status"],"UNVERIFIED")
        self.assertIn("RUN_RECORDS_REJECTED",result["flags"])
        self.assertNotIn("SCHEDULE_GAP",result["flags"])
        self.assertNotIn("SECRET",str(result))
        self.assertNotIn("bad.example",str(result))
        safe,invalid,valid=sanitize_runs(payload(run(3),run(3),run(4,-10),{"status":[]},[]),NOW)
        self.assertTrue(valid)
        self.assertEqual((len(safe),invalid),(1,4))

    def test_timestamp_recomputed_and_missing(self):
        a=audit(5)
        a["audit"]["sources"]["sports"]["observed_utc"]=iso(-5)
        result=diagnose(payload(run(age=10)),a,NOW)
        self.assertEqual(result["snapshots"]["sports"]["freshness"],"FUTURE")
        self.assertEqual(result["status"],"UNVERIFIED")
        self.assertEqual(diagnose(payload(run(age=10)),None,NOW)["status"],"UNVERIFIED")

    def test_one_fixed_request_and_no_redirect(self):
        opener=Mock()
        opener.open.return_value=io.BytesIO(json.dumps(payload(run())).encode())
        data,err,calls=fetch_runs("test-token",opener=opener)
        self.assertEqual((err,calls),(None,1))
        req=opener.open.call_args.args[0]
        self.assertEqual(req.full_url,URL)
        self.assertEqual(req.method,"GET")
        self.assertEqual(req.get_header("Authorization"),"Bearer test-token")
        self.assertEqual(opener.open.call_args.kwargs["timeout"],8)
        opener.open.assert_called_once()
        self.assertIsNone(NoRedirect().redirect_request(req,None,302,"",{},"https://example.com"))

    def test_http_errors_and_bounds(self):
        for error,expected in [(HTTPError(URL,429,"secret",{},None),"HTTP_429"),
                               (URLError("secret"),"METADATA_UNAVAILABLE")]:
            opener=Mock()
            opener.open.side_effect=error
            self.assertEqual(fetch_runs(opener=opener),(None,expected,1))
            opener.open.assert_called_once()
        opener=Mock()
        opener.open.return_value=io.BytesIO(b"x"*(MAX_RESPONSE+1))
        self.assertEqual(fetch_runs(opener=opener),(None,"RESPONSE_TOO_LARGE",1))


if __name__=="__main__":
    unittest.main()
