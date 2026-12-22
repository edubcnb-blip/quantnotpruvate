import unittest
from datetime import datetime, timedelta, timezone
from history_recovery import recover_history, final_from_schedule

NOW = datetime(2026, 12, 22, 15, tzinfo=timezone.utc)
def event(eid, days=5, completed=True):
    def team(id, label, side, score):
        return dict(team=dict(id=id, displayName=label), homeAway=side, score={"value":score})
    return dict(id=eid, date=(NOW-timedelta(days=days)).isoformat(), competitions=[
        dict(status=dict(type=dict(completed=completed)), competitors=[
             team("H","Home","home",17),team("A","Away","away",10)])])

class RecoveryTests(unittest.TestCase):
    def test_final_validation(self):
        row=final_from_schedule("NCAAF",event("1"),"H",NOW-timedelta(days=1))
        self.assertEqual((row["home_score"],row["away_score"],row["totals"]),(17,10,27))
        self.assertNotIn("totals_h1",row)
        self.assertIsNone(final_from_schedule("NCAAF",event("2",days=0),"H",NOW-timedelta(days=1)))
        self.assertIsNone(final_from_schedule("NCAAF",event("3",completed=False),"H",NOW-timedelta(days=1)))
        self.assertIsNone(final_from_schedule("NCAAF",event("4"),"X",NOW-timedelta(days=1)))

    def test_missing_display_names_do_not_block_identity_based_history(self):
        e = event("named-ids")
        for participant in e["competitions"][0]["competitors"]:
            del participant["team"]["displayName"]
        row = final_from_schedule("NCAAF",e,"H",NOW-timedelta(days=1))
        self.assertEqual((row["home_id"],row["away_id"],row["home_score"]),("H","A",17))
        self.assertIsNone(row["home"])

    def test_recovery_duplicates_cap_and_opponent_coverage(self):
        calls=[]
        def fetch(path, team):
            calls.append((path,team))
            return {"events":[event("1"),event("1"),event("2"),event("3"),event("recent",days=0)]}
        upcoming=[dict(sport="NCAAF",home_id="H",away_id="A"),dict(sport="NBA",home_id="X",away_id="Y")]
        rows,health=recover_history(upcoming,[],NOW,fetch,max_requests=1)
        self.assertEqual(len(rows),3)
        self.assertEqual(health["teams_still_missing"],2)
        self.assertEqual(health["requests"],1)
        self.assertEqual(health["attempts"][0]["events_seen"],5)
        self.assertEqual(health["attempts"][0]["rejected"],{"ALREADY_PRESENT":1,"EMBARGO_OR_FUTURE":1})
        self.assertEqual(calls[0][0],"football/college-football")
        repeated,recheck=recover_history(upcoming[:1],rows,NOW,fetch)
        self.assertEqual((repeated,recheck["requests"]),([],0))

    def test_source_failure(self):
        def fetch(path,team):
            raise TimeoutError()
        rows,health=recover_history([dict(sport="NCAAF",home_id="H",away_id="A")],[],NOW,fetch,max_requests=1)
        self.assertEqual(rows,[])
        self.assertEqual(health["attempts"][0]["status"],"TimeoutError")
