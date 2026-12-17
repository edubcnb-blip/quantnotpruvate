import sqlite3,tempfile,unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from pregame_context import stamp
from player_history import final_identity,observations,projection,run

class PlayerHistoryTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,17,12,tzinfo=timezone.utc)
    def fixture(self,sport,idx,group,labels,stats,team="a"):
        start=self.now-timedelta(days=idx+1)
        comp={"id":str(idx),"date":start.isoformat(),"status":{"type":{"state":"post","completed":True}},
              "competitors":[{"homeAway":"home","team":{"id":"a"}},{"homeAway":"away","team":{"id":"b"}}]}
        identity=final_identity(sport,str(idx),{"header":{"id":str(idx),"competitions":[comp]}},start+timedelta(hours=3))
        return {"sport":sport,"id":str(idx),"start":start.isoformat(),"teams":{"home":{"id":"a"},"away":{"id":"b"}},
          "event_details":{"status":"CONNECTED","game_clock":{"state":"post"},"final_boxscore_identity":identity,
             "player_statistics":[{"team":{"id":team},"statistics":[{"name":group,"labels":labels,
                "athletes":[{"athlete":{"id":"42","displayName":"Test Athlete"},"stats":stats}]}]}]}}
    def upcoming(self,sport):
        start=self.now+timedelta(hours=3)
        return {"sport":sport,"id":"future","start":start.isoformat(),"teams":{"home":{"id":"a"},"away":{"id":"b"}},
          "scoreboard_context":{"sport":sport,"event_id":"future","start_utc":start.isoformat(),"home_id":"a","away_id":"b","state":"pre",
              "observed_utc":self.now.isoformat(),"source":"ESPN_SCOREBOARD"}}
    def test_nfl_attempts_and_negative_rushing_yards(self):
        g=self.fixture("NFL",2,"passing",["C/ATT","YDS","TD","INT"],["20/30","245","2","1"])
        _,rows=observations(g,self.now)
        p=next(r for r in rows if r["market"]=="player_pass_yds")
        self.assertEqual(p["actual"],245)
        self.assertEqual(p["exposure"],30)
        self.assertEqual(p["exposure_type"],"pass_attempts")
        g=self.fixture("NFL",2,"rushing",["CAR","YDS","TD"],["2","-3","0"])
        _,rows=observations(g,self.now)
        self.assertEqual(next(r for r in rows if r["market"]=="player_rush_yds")["actual"],-3)
    def test_nhl_time_on_ice_and_nba_minutes(self):
        for sport,group,labels,stats,market,amount in [
            ("NHL","forwards",["G","A","S","TOI"],["1","2","4","19:30"],"player_points",19.5),
            ("NBA","starters",["PTS","REB","AST","MIN"],["20","5","8","30:30"],"player_points_rebounds_assists",30.5)]:
            _,rows=observations(self.fixture(sport,2,group,labels,stats),self.now)
            self.assertEqual(next(r for r in rows if r["market"]==market)["exposure"],amount)
    def test_mismatch_and_nonappearance_rejected(self):
        g=self.fixture("NBA",2,"starters",["PTS","MIN"],["0","0"])
        self.assertEqual(observations(g,self.now),(None,[]))
        g=self.fixture("NBA",2,"starters",["PTS","MIN"],["20","30"])
        g["teams"]["home"]["id"]="c"
        self.assertEqual(observations(g,self.now),(None,[]))
    def test_no_future_or_recent_leakage(self):
        rows=[]
        for i in range(5):
            _,obs=observations(self.fixture("NBA",i,"starters",["PTS","MIN"],["20","30"]),self.now)
            rows.extend(obs)
        p=projection(rows,self.now)
        self.assertEqual(p["projected_stat"],20)
        self.assertEqual(p["method"],"EXPOSURE_SHRINKAGE")
        late=dict(rows[0],observed_utc=(self.now+timedelta(hours=1)).isoformat(),actual=1000)
        self.assertEqual(p,projection(rows+[late],self.now))
    def test_persistent_forecast_and_actual_grade(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"player.db"
            finals=[self.fixture("NHL",i,"forwards",["G","A","S","TOI"],["1","1","3","18:00"]) for i in range(5)]
            future=self.upcoming("NHL")
            output={"games":[*finals,future]}
            health=run(output,path,self.now)
            self.assertEqual(health["history_by_sport"]["NHL"]["events"],5)
            self.assertEqual(health["additional_requests"],0)
            self.assertTrue(future["player_history_research"]["rows"])
            self.assertTrue(all(r["participation"]=="CURRENT_ROSTER_AND_PLAYING_TIME_UNVERIFIED" for r in future["player_history_research"]["rows"]))
            future_start=stamp(future["start"])
            done=self.fixture("NHL",1,"forwards",["G","A","S","TOI"],["0","0","1","19:00"])
            done["id"]="future";done["start"]=future["start"]
            done["event_details"]["final_boxscore_identity"].update(event_id="future",start_utc=future["start"],
                 observed_utc=(future_start+timedelta(hours=3)).isoformat())
            result=run({"games":[done]},path,future_start+timedelta(hours=4))
            metric=next(r for r in result["metrics"] if r["market"]=="player_shots_on_goal")
            self.assertEqual(metric["graded"],1)
            self.assertEqual(metric["mae"],2)
            with sqlite3.connect(path) as db:
                row=db.execute("SELECT prediction_utc,projected_stat,actual FROM player_forecasts WHERE event_id='future' AND market='player_shots_on_goal'").fetchone()
            self.assertEqual(row,(self.now.isoformat(),3.,1.))

if __name__=="__main__":unittest.main()
