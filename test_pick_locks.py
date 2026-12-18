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
        self.run_at("23:00",.521)
        self.assertEqual(self.run_at("23:29",.53)["locked_results"],[])
        late=self.run_at("23:31",.41)
        self.assertEqual(late["predictions"][0]["predicted_winner"],"Bruins")
        final=dict(results=[dict(row("17:00",.484),result="CORRECT",actual_winner="Blues",final_home_score=3,final_away_score=5)],predictions=[])
        apply_locks(late,final,"2026-12-18T03:00:00Z")
        r=final["locked_results"][0]
        self.assertEqual((r["result"],len(r["changes"])),("INCORRECT",1))
        self.assertAlmostEqual(r["brier"],.53**2)

    def test_exact_boundary(self):
        self.assertTrue(self.run_at("23:30",.55)["locked_results"][0]["locked"])

    def test_no_backfill(self):
        self.assertEqual(self.run_at("23:31",.55)["predictions"][0]["status"],"NO_LOCK")
        self.assertFalse(self.prior["locked_results"])

    def test_outage(self):
        self.run_at("20:00",.6)
        self.assertEqual(self.run_at("23:45")["locked_results"][0]["predicted_winner"],"Bruins")
