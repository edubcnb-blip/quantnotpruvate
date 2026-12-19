import unittest
import pandas as pd
import requests
from torch_schedule import refresh
from torch_prospective import upcoming_games


class Response:
    def __init__(self,events):
        self.events=events
    def raise_for_status(self):
        pass
    def json(self):
        return {"events":self.events}


class Session:
    def __init__(self,now,fail=False):
        self.now=now
        self.fail=fail
        self.calls=[]
    def get(self,url,params,timeout):
        self.calls.append((url,params))
        if self.fail:
            raise requests.ConnectionError("offline fixture")
        sport=url.split("/")[-2]
        if params["dates"] != (self.now+pd.Timedelta(days=1)).strftime("%Y%m%d"):
            return Response([])
        base=dict(id=sport,date=(self.now+pd.Timedelta(hours=20)).isoformat(),
                  status={"type":{"state":"pre","completed":False}},
                  competitions=[{"competitors":[{"homeAway":"home","team":{"id":"10"}},
                                                  {"homeAway":"away","team":{"id":"20"}}]}])
        live=dict(base,id="old",status={"type":{"state":"in","completed":False}})
        return Response([base,live])


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.now=pd.Timestamp("2026-12-19T03:00:00Z")
        self.g=dict(id="old",sport="NBA",start=(self.now+pd.Timedelta(hours=10)).isoformat(),
                    status="Scheduled",teams={"home":{"id":"1"},"away":{"id":"2"}})
        self.snapshot={"games":[self.g],"updated_utc":self.now.isoformat()}

    def test_five_sports_bounded_and_no_live(self):
        session=Session(self.now)
        result=refresh(self.snapshot,self.now,session=session,clock=lambda:self.now)
        self.assertEqual(result["schedule_requests"],15)
        games,status=upcoming_games(result,self.now)
        self.assertEqual({x["sport"] for x in games},{"NBA","NFL","NHL","NCAAB","NCAAF"})
        self.assertEqual(len(games),5)
        self.assertTrue(all(g["schedule_source"]=="ESPN_DATED_SCOREBOARD" for g in games))
        self.assertTrue(all("/scoreboard" in url for url,_ in session.calls))

    def test_fallback_does_not_create_freshness(self):
        session=Session(self.now,fail=True)
        result=refresh(self.snapshot,self.now,session=session,clock=lambda:self.now)
        self.assertEqual(len(upcoming_games(result,self.now)[0]),1)
        self.assertEqual(upcoming_games(result,self.now)[0][0]["schedule_source"],"DASHBOARD_CACHE")
        stale=dict(self.snapshot,updated_utc=(self.now-pd.Timedelta(hours=13)).isoformat())
        result=refresh(stale,self.now,session=session,clock=lambda:self.now)
        self.assertEqual(upcoming_games(result,self.now)[0],[])

if __name__=="__main__":
    unittest.main()
