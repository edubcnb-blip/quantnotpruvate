import copy,json,unittest
from datetime import datetime,timedelta,timezone
from unittest.mock import Mock
from observe_lock_publication import capture
from pick_locks import key

NOW=datetime(2027,1,1,18,59,tzinfo=timezone.utc)
def fixture():
    cutoff=NOW+timedelta(minutes=1)
    r={"sport":"NBA","event_id":"1","start_utc":(cutoff+timedelta(hours=1)).isoformat(),
       "home":"Home","away":"Away","predicted_winner":"Home","raw_home_probability":.7,"raw_away_probability":.3,
       "model_sha256":"fixture","prediction_utc":(NOW-timedelta(minutes=6)).isoformat(),
       "observed_utc":(NOW-timedelta(minutes=5)).isoformat(),"cutoff_utc":cutoff.isoformat(),
       "effective_cutoff_utc":cutoff.isoformat(),"lock_confirmed_utc":(NOW-timedelta(seconds=1)).isoformat(),
       "seal_reason":"PRE_CUTOFF_PERSISTED_CANDIDATE","lock_confirmation_status":"ON_TIME",
       "precutoff_observation_verified":True,"publication_verified":False,"locked":True,"status":"RESEARCH_FORECAST"}
    return {"mode":"TRACK_ONLY","scope":"TEAM_OUTCOME_RESEARCH","lock_policy":1,"pick_ledger":{key(r):r}}
def raw(x):return json.dumps(x).encode()
class PublicationTest(unittest.TestCase):
    def status(self,served=None,end=NOW+timedelta(seconds=2),source="github-main"):
        doc=fixture();before=copy.deepcopy(doc)
        fetch=Mock(return_value=(raw(doc if served is None else served),source))
        result=capture(doc,raw(doc),"a"*40,clock=Mock(side_effect=[NOW,end]),fetch=fetch)
        fetch.assert_called_once()
        self.assertEqual(doc,before)
        self.assertFalse(next(iter(doc["pick_ledger"].values()))["publication_verified"])
        return result["rows"][0]["status"]
    def test_actual_identical_served_lock_before_cutoff(self):
        self.assertEqual(self.status(),"VERIFIED_SERVED_BEFORE_CUTOFF")
    def test_response_after_deadline_is_not_certified(self):
        self.assertEqual(self.status(end=NOW+timedelta(minutes=2)),"OBSERVATION_OUTSIDE_DEADLINE")
    def test_old_or_different_lock_is_not_certified(self):
        served=fixture();next(iter(served["pick_ledger"].values()))["raw_home_probability"]=.8
        self.assertEqual(self.status(served),"LOCK_NOT_CONFIRMED_AT_ENDPOINT")
    def test_fallback_refused(self):
        self.assertEqual(self.status(source="deployed-fallback"),"SOURCE_UNVERIFIED")
    def test_no_upcoming_candidate_no_network(self):
        doc=fixture();fetch=Mock()
        self.assertIsNone(capture(doc,raw(doc),"a"*40,clock=lambda:NOW+timedelta(hours=2),fetch=fetch))
        fetch.assert_not_called()
    def test_failed_read_never_certifies(self):
        doc=fixture()
        proof=capture(doc,raw(doc),"a"*40,clock=Mock(side_effect=[NOW,NOW]),fetch=Mock(side_effect=OSError()))
        self.assertEqual(proof["rows"][0]["status"],"SOURCE_UNVERIFIED")

if __name__=="__main__": unittest.main()
