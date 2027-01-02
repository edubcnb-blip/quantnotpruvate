import unittest
from datetime import datetime,timezone
from overnight_window import decide

NOW=datetime(2027,1,2,7,16,tzinfo=timezone.utc)
REF="refs/heads/main"
CURRENT={"id":20,"status":"in_progress","created_at":"2027-01-02T07:15:00Z","run_started_at":"2027-01-02T07:15:01Z"}
class WindowTest(unittest.TestCase):
    def test_valid_and_nonmain(self):
        self.assertEqual(decide(NOW,20,[CURRENT],REF),"ALLOW")
        self.assertEqual(decide(NOW,20,[CURRENT],"refs/heads/test"),"OUTSIDE_WINDOW")
        self.assertEqual(decide(NOW.replace(hour=15),20,[CURRENT],REF),"OUTSIDE_WINDOW")
    def test_prior_attempt_and_later_queued(self):
        earlier={**CURRENT,"id":19,"status":"completed"}
        self.assertEqual(decide(NOW,20,[CURRENT,earlier],REF),"ALREADY_ATTEMPTED")
        later={**CURRENT,"id":21,"status":"queued"}
        self.assertEqual(decide(NOW,20,[CURRENT,later],REF),"ALLOW")
    def test_earlier_wrong_hour_and_delayed_start(self):
        earlier={**CURRENT,"id":19,"created_at":"2027-01-02T06:15:00Z","run_started_at":"2027-01-02T06:16:00Z","status":"completed"}
        self.assertEqual(decide(NOW,20,[CURRENT,earlier],REF),"ALLOW")
        self.assertEqual(decide(NOW,20,[CURRENT,{**earlier,"run_started_at":"2027-01-02T07:00:00Z"}],REF),"ALREADY_ATTEMPTED")
    def test_missing_and_invalid_metadata_fail_closed(self):
        self.assertEqual(decide(NOW,20,[],REF),"CURRENT_RUN_NOT_VISIBLE")
        self.assertEqual(decide(NOW,20,[CURRENT,None],REF),"INVALID_METADATA")
    def test_daylight_saving(self):
        summer=datetime(2027,7,1,6,16,tzinfo=timezone.utc)
        self.assertEqual(decide(summer,20,[CURRENT],REF),"ALLOW")

if __name__=="__main__": unittest.main()
