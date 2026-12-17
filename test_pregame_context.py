import unittest
from datetime import datetime,timedelta,timezone
from pregame_context import scoreboard_context,summary_context,matches,collect_near_term,schedule_rest
from intelligence_engine import build_intelligence

class PregameTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,17,12,tzinfo=timezone.utc)
        self.start=self.now+timedelta(hours=2)
        self.game=dict(sport="NBA",event_id="1",home_id="a",away_id="b",home="Alpha",away="Beta",date=self.start)
        self.comp={"id":"1","date":self.start.isoformat(),"status":{"type":{"state":"pre","completed":False}},
                   "competitors":[{"homeAway":"home","team":{"id":"a"}},{"homeAway":"away","team":{"id":"b"}}],
                   "venue":{"fullName":"Example Arena"},"neutralSite":False}
        self.event={"id":"1","date":self.start.isoformat(),"status":self.comp["status"],"competitions":[self.comp]}
        self.payload={"header":{"id":"1","competitions":[self.comp]},
                      "injuries":[{"team":{"id":"a"},"injuries":[{"athlete":{"id":"42","displayName":"Fixture Player"},"status":"Questionable"}]},
                                  {"team":{"id":"wrong"},"injuries":[{"athlete":{"id":"43","displayName":"Wrong player"},"status":"Out"}]}]}
    def test_scoreboard_schedule_only_not_injury_or_lineup(self):
        s=scoreboard_context("NBA",self.event,self.now)
        self.assertTrue(matches(s,self.game,self.now))
        r=build_intelligence([dict(self.game,scoreboard_context=s)],[],self.now,{})
        v=r["predictions"][0]["validation"]
        self.assertEqual(v["status"],"SCHEDULE_ONLY")
        self.assertEqual(v["venue"],"Example Arena")
        self.assertIsNone(v["injury_report_groups"])
        self.assertIn("confirmed_lineups",v["unverified"])
        self.assertEqual(r["validation_coverage"]["schedule_verified"],1)
        self.assertEqual(r["validation_coverage"]["confirmed_lineups"],0)
    def test_reject_wrong_start_team_or_stale(self):
        s=scoreboard_context("NBA",self.event,self.now)
        self.assertFalse(matches(s,dict(self.game,away_id="c"),self.now))
        self.assertFalse(matches(s,dict(self.game,date=self.start+timedelta(minutes=15)),self.now))
        self.assertFalse(matches(s,self.game,self.now+timedelta(minutes=61)))
        self.assertFalse(matches(s,self.game,self.now-timedelta(minutes=1)))
        self.assertIsNone(scoreboard_context("NBA",dict(self.event,date=(self.start+timedelta(minutes=1)).isoformat()),self.now))
    def test_summary_only_reported_status(self):
        s=summary_context("NBA","1",self.payload,self.now)
        self.assertEqual(s["injury_report_groups"],2)
        self.assertEqual(len(s["reported_injuries"]),1)
        self.assertEqual(s["reported_injuries"][0]["reported_status"],"Questionable")
        r=build_intelligence([self.game],[],self.now,{},summary_records={("NBA","1"):s})
        self.assertEqual(r["predictions"][0]["validation"]["status"],"PARTIAL")
        self.assertIn("player_availability_not_confirmed",r["predictions"][0]["validation"]["unverified"])
        self.assertIsNone(summary_context("NBA","wrong",self.payload,self.now))
        invalid=dict(self.payload,header={"id":"1","competitions":[dict(self.comp,status={"type":{"state":"in"}})]})
        self.assertIsNone(summary_context("NBA","1",invalid,self.now))
    def test_summary_reuse_and_bounded_fetch(self):
        s=summary_context("NBA","1",self.payload,self.now)
        calls=[]
        def fetch(sport,eid):
            calls.append(eid)
            return self.payload
        records,health=collect_near_term([self.game],{},[s],self.now,fetch,lambda:self.now)
        self.assertEqual(health["extra_public_summary_requests"],0)
        self.assertEqual(len(records),1)
        self.assertEqual(calls,[])
        games=[dict(self.game,event_id=str(i),date=self.start+timedelta(minutes=i)) for i in range(2,20)]
        games.append(dict(self.game,event_id="far",date=self.start+timedelta(hours=8)))
        records,health=collect_near_term(games,{},[],self.now,fetch,lambda:self.now,limit=100)
        self.assertEqual(len(calls),8)
        self.assertEqual(health["extra_public_summary_requests"],8)
        self.assertEqual(len(records),0)
    def test_rate_limit_stops_requests(self):
        class Resp:status_code=429
        class Error(Exception):response=Resp()
        def fetch(*args):raise Error()
        games=[self.game,dict(self.game,event_id="2")]
        _,health=collect_near_term(games,{},[],self.now,fetch,lambda:self.now)
        self.assertEqual(health["extra_public_summary_requests"],1)
        self.assertEqual(health["stopped_reason"],"HTTP_429")
    def test_rest_distinguishes_scheduled_and_final(self):
        final=dict(self.game,event_id="past",date=self.now-timedelta(hours=20))
        later=dict(self.game,event_id="later",date=self.start+timedelta(hours=24))
        r=schedule_rest([self.game,later],[final],self.now)
        self.assertEqual(r[("NBA","1")]["home"]["projected_gap_hours"],22)
        self.assertEqual(r[("NBA","later")]["home"]["projected_gap_hours"],24)
        self.assertEqual(r[("NBA","later")]["home"]["gap_basis"],"PRIOR_SCHEDULED_START")
        self.assertEqual(r[("NBA","later")]["home"]["intervening_scheduled_games"],1)

if __name__=="__main__":unittest.main()
