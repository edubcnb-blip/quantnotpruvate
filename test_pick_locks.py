import unittest
from pick_locks import apply_locks

def row(time, p):
    return dict(sport="NHL",event_id="401892946",start_utc="2026-12-18T00:00:00Z",
                prediction_utc="2026-12-17T"+time+":00Z",home="Bruins",away="Blues",
                raw_home_probability=p,raw_away_probability=1-p,model_sha256="abc",
                status="RESEARCH_FORECAST",predicted_winner="Bruins" if p>.5 else "Blues")

class LockTest(unittest.TestCase):
    def run_at(self, time, p=None, **fields):
        payload=dict(predictions=[] if p is None else [row(time,p)],results=[dict(row("17:00",.484),**fields)])
        apply_locks(getattr(self,"prior",{}),payload,"2026-12-17T"+time+":00Z")
        self.prior=payload
        return payload

    def test_flip_and_correction(self):
        self.run_at("17:00",.484)
        self.run_at("22:45",.521)
        self.assertEqual(self.run_at("22:59",.53)["locked_results"],[])
        late=self.run_at("23:01",.41)
        self.assertEqual(late["predictions"][0]["predicted_winner"],"Bruins")
        final=dict(results=[dict(row("17:00",.484),result="CORRECT",actual_winner="Blues",final_home_score=3,final_away_score=5)],predictions=[])
        apply_locks(late,final,"2026-12-18T03:00:00Z")
        r=final["locked_results"][0]
        self.assertEqual((r["result"],len(r["changes"])),("INCORRECT",1))
        self.assertAlmostEqual(r["brier"],.53**2)

    def test_exact_boundary(self):
        entry = self.run_at("23:00",.55)["locked_results"][0]
        self.assertTrue(entry["locked"])
        self.assertEqual(entry["lock_confirmation_status"],"ON_TIME")
        self.assertEqual(entry["lock_confirmed_utc"],"2026-12-17T23:00:00+00:00")

    def test_no_backfill(self):
        self.assertEqual(self.run_at("23:01",.55)["predictions"][0]["status"],"NO_LOCK")
        self.assertFalse(self.prior["locked_results"])

    def test_outage(self):
        self.run_at("20:00",.6)
        entry = self.run_at("23:45")["locked_results"][0]
        self.assertEqual(entry["predicted_winner"],"Bruins")
        self.assertEqual(entry["lock_confirmation_status"],"LATE")
        self.assertEqual(self.run_at("23:50")["locked_results"][0]["lock_confirmed_utc"],entry["lock_confirmed_utc"])

    def test_pre_collection_seals_existing_candidate_before_cutoff(self):
        from copy import deepcopy
        prior=self.run_at("22:40",.6)
        result=deepcopy(prior)
        apply_locks(prior,result,"2026-12-17T22:45:00Z",record_candidates=False)
        entry=result["locked_results"][0]
        self.assertEqual(entry["lock_confirmation_status"],"ON_TIME")
        self.assertEqual(entry["seal_reason"],"PRE_CUTOFF_PERSISTED_CANDIDATE")
        self.assertEqual(entry["confirmation_delay_seconds"],-900)
        self.assertFalse(entry["publication_verified"])
        self.prior=result
        after=self.run_at("22:59",.45)
        self.assertEqual(after["predictions"][0]["predicted_winner"],"Bruins")
        self.assertEqual(after["locked_results"][0]["lock_confirmed_utc"],entry["lock_confirmed_utc"])

    def test_early_seal_requires_fresh_candidate_and_window(self):
        from copy import deepcopy
        prior=self.run_at("20:00",.6)
        for time in ("22:44:59","22:59:59"):
            result=deepcopy(prior)
            apply_locks(prior,result,"2026-12-17T"+time+"Z",record_candidates=False)
            self.assertEqual(result["locked_results"],[])
    def test_migrate_legacy_unconfirmed_and_preserve_confirmed(self):
        from copy import deepcopy
        prior=self.run_at("22:40",.6)
        entry=next(iter(prior["pick_ledger"].values()))
        entry["cutoff_utc"]="2026-12-17T23:30:00Z"
        result=deepcopy(prior)
        apply_locks(prior,result,"2026-12-17T23:10:00Z",record_candidates=False)
        self.assertTrue(result["predictions"][0]["locked"])
        self.assertEqual(result["predictions"][0]["cutoff_utc"],"2026-12-17T23:00:00+00:00")
        entry["observed_utc"]="2026-12-17T23:10:00Z"
        result=deepcopy(prior)
        apply_locks(prior,result,"2026-12-17T23:20:00Z",record_candidates=False)
        self.assertEqual(result["predictions"][0]["status"],"NO_LOCK")
        self.assertFalse(result["locked_results"])
        entry["locked"]=True
        result=deepcopy(prior)
        apply_locks(prior,result,"2026-12-17T23:40:00Z",record_candidates=False)
        self.assertEqual(result["locked_results"][0]["cutoff_utc"],"2026-12-17T23:30:00Z")

    def test_disputed_final_retains_locked_grade_and_frozen_fields(self):
        from copy import deepcopy
        self.run_at("22:45",.6)
        prior=self.run_at("23:00",.6)
        final=dict(results=[dict(row("17:00",.6),result="CORRECT",actual_winner="Bruins",final_home_score=5,final_away_score=2)],predictions=[])
        apply_locks(prior,final,"2026-12-18T03:00:00Z")
        before=deepcopy(final["locked_results"][0])
        evidence={"reason":"FINAL_SCHEDULE_IDENTITY_UNVERIFIED","observed_final_start_utc":"2026-12-18T00:30:00Z","observed_utc":"2026-12-18T03:05:00Z"}
        pending=dict(results=[dict(row("17:00",.6),result="PENDING",grading_reason=evidence["reason"],final_identity_disputes=[evidence])],predictions=[])
        apply_locks(final,pending,"2026-12-18T03:05:00Z")
        grade=pending["locked_results"][0]
        self.assertEqual(grade["result"],"PENDING")
        self.assertEqual(grade["previous_grade"]["result"],"CORRECT")
        self.assertEqual(grade["final_identity_disputes"],[evidence])
        for field in ("start_utc","prediction_utc","lock_confirmed_utc","raw_home_probability","predicted_winner"):
            self.assertEqual(grade[field],before[field])
        self.assertEqual(final["locked_results"][0],before)
        second=deepcopy(pending)
        apply_locks(pending,second,"2026-12-18T03:10:00Z")
        self.assertEqual(second["locked_results"][0]["final_identity_disputes"],[evidence])
        self.assertEqual(second["locked_results"][0]["previous_grade"],grade["previous_grade"])
