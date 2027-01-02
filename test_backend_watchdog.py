import json
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from backend_watchdog import assess,decision
from persist_run_evidence import publish,SOURCES

NOW=datetime(2026,12,25,5,12,tzinfo=timezone.utc)

class WatchdogTests(unittest.TestCase):
    def setup_data(self, root, captured):
        root=Path(root); (root/"public").mkdir(exist_ok=True)
        for _,(file,stamp,array) in SOURCES.items():
            (root/"public"/file).write_text(json.dumps({"mode":"TRACK_ONLY",stamp:captured.isoformat(),array:[]}))
        return root/publish(root,"123","1","a"*40,captured)
    def test_valid_previous_day_receipt_across_midnight(self):
        with tempfile.TemporaryDirectory() as root:
            self.setup_data(root,NOW-timedelta(minutes=20))
            self.assertEqual(assess(root,NOW),[])
    def test_fresh_but_unarchived_source_triggers_recovery(self):
        with tempfile.TemporaryDirectory() as root:
            self.setup_data(root,NOW)
            p=Path(root)/"public"/"model_predictions.json"
            d=json.loads(p.read_text()); d["predictions"]=[{"example":1}]
            p.write_text(json.dumps(d))
            self.assertIn("totals_NOT_ARCHIVED",assess(root,NOW))
    def test_stale_and_missing_receipt(self):
        with tempfile.TemporaryDirectory() as root:
            self.setup_data(root,NOW-timedelta(minutes=90))
            self.assertIn("RECEIPT_STALE",assess(root,NOW))
        with tempfile.TemporaryDirectory() as root:
            self.assertIn("RECEIPT_MISSING",assess(root,NOW))
    def test_tampered_archive_disallowed(self):
        with tempfile.TemporaryDirectory() as root:
            p=self.setup_data(root,NOW)
            (Path(root)/json.loads(p.read_text())["snapshot_path"]).write_bytes(b"bad")
            self.assertIn("RECEIPT_INVALID",assess(root,NOW))
    def test_no_duplicate_and_cooldown(self):
        self.assertEqual(decision([],[],NOW),"HEALTHY")
        self.assertEqual(decision(["STALE"],[{"status":"queued"}],NOW),"BACKEND_ALREADY_ACTIVE")
        self.assertEqual(decision(["STALE"],[{"status":"completed","event":"workflow_dispatch","created_at":(NOW-timedelta(minutes=29)).isoformat()}],NOW),"RECOVERY_COOLDOWN")
        self.assertEqual(decision(["STALE"],[{"status":"completed","event":"workflow_dispatch","created_at":(NOW-timedelta(minutes=30)).isoformat()}],NOW),"DISPATCH_FREE_ONLY")
        self.assertEqual(decision(["STALE"],[],NOW),"DISPATCH_FREE_ONLY")
    def test_preventive_age_boundary(self):
        with tempfile.TemporaryDirectory() as root:
            self.setup_data(root,NOW-timedelta(minutes=25))
            self.assertEqual(assess(root,NOW),[])
            self.assertIn("RECEIPT_STALE",assess(root,NOW+timedelta(seconds=1)))
    def test_due_report_overrides_freshness_but_terminal_or_future_does_not(self):
        for status,delta,expected in [
            ("PENDING",-1,True),("AWAITING_SOURCE",-1,True),
            ("RECORDED",-1,False),("MISSED",-1,False),("PENDING",1,False)]:
            with self.subTest(status=status,delta=delta), tempfile.TemporaryDirectory() as root:
                self.setup_data(root,NOW-timedelta(minutes=1))
                p=Path(root)/"public"/"daily_reports.json"
                d=json.loads(p.read_text())
                d["reports"]=[{"status":status,"scheduled_utc":(NOW+timedelta(minutes=delta)).isoformat()}]
                p.write_text(json.dumps(d))
                publish(Path(root),"124","1","a"*40,NOW)
                self.assertEqual("REPORT_SLOT_DUE" in assess(root,NOW),expected)
    def test_new_report_deadline_overrides_cooldown_once(self):
        due=NOW-timedelta(minutes=1)
        dispatch=lambda at: {"status":"completed","event":"workflow_dispatch","created_at":at.isoformat()}
        old=dispatch(NOW-timedelta(minutes=15))
        for runs,stamp,expected in [
            ([old],due,"DISPATCH_FREE_ONLY"),
            ([old,dispatch(NOW)],due,"RECOVERY_COOLDOWN"),
            ([dispatch(NOW-timedelta(minutes=2))],due,"RECOVERY_COOLDOWN"),
            ([old],NOW+timedelta(minutes=1),"RECOVERY_COOLDOWN"),
            ([old],None,"RECOVERY_COOLDOWN"),
            ([old,{"status":"queued"}],due,"BACKEND_ALREADY_ACTIVE"),
            ([old,{"status":"completed","event":"schedule","created_at":NOW.isoformat()}],due,"RECOVERY_COOLDOWN"),
        ]:
            with self.subTest(runs=runs,stamp=stamp):
                self.assertEqual(decision(["REPORT_SLOT_DUE"],runs,NOW,due_report_utc=stamp),expected)
    def test_deadline_exception_requires_fresh_verified_reports(self):
        with tempfile.TemporaryDirectory() as root:
            self.setup_data(root,NOW-timedelta(minutes=1))
            p=Path(root)/"public"/"daily_reports.json"
            d=json.loads(p.read_text())
            d["reports"]=[{"status":"PENDING","scheduled_utc":(NOW-timedelta(seconds=10)).isoformat()}]
            p.write_text(json.dumps(d))
            publish(Path(root),"124","1","a"*40,NOW)
            details={}
            assess(root,NOW,details=details)
            self.assertIn("due_report_utc",details)
            d["mutation"]=True;p.write_text(json.dumps(d))
            details={}
            assess(root,NOW,details=details)
            self.assertNotIn("due_report_utc",details)

    def test_invalid_run_list_fails_closed(self):
        with self.assertRaises(ValueError): decision(["STALE"],{},NOW)

if __name__=="__main__": unittest.main()
