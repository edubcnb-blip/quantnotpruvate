import sqlite3
import tempfile
import unittest
from pathlib import Path
from live_pace import clock_pace, extract_stats, enrich_live_player_pace

def table(name, labels, stats, player="Fixture Player", aid="1"):
    return {"name":name,"labels":labels,"athletes":[{"athlete":{"displayName":player,"id":aid},"stats":stats}]}

class LivePaceTest(unittest.TestCase):
    def test_clock(self):
        for sport,period,clock in (("NBA",2,"0:00"),("NFL",2,"0:00"),("NHL",2,"10:00")):
            self.assertEqual(clock_pace(sport,dict(state="in",period=period,clock=clock)),(.5,False))
        self.assertEqual(clock_pace("NBA",dict(state="in",period=1,clock="11:00")),(None,False))
        self.assertEqual(clock_pace("NBA",dict(state="in",period=5,clock="3:00")),(None,True))
        self.assertEqual(clock_pace("NBA",dict(state="post",period=4,clock="0:00")),(None,False))
    def test_stats(self):
        nba=extract_stats("NBA",[{"statistics":[table("players",["PTS","REB","AST","3PT"],["12","5","3","2-6"])]}])
        self.assertEqual(nba["fixtureplayer"]["player_points_rebounds_assists"],20)
        self.assertEqual(nba["fixtureplayer"]["player_threes"],2)
        nfl=extract_stats("NFL",[{"statistics":[table("passing",["C/ATT","YDS"],["10/20","112"]),table("rushing",["YDS"],["-3"])]}])
        self.assertEqual(nfl["fixtureplayer"]["player_pass_completions"],10)
        self.assertEqual(nfl["fixtureplayer"]["player_rush_yds"],-3)
        nhl=extract_stats("NHL",[{"statistics":[table("forwards",["G","A","S"],["1","2","4"])]}])
        self.assertEqual(nhl["fixtureplayer"]["player_points"],3)
        self.assertEqual(nhl["fixtureplayer"]["player_shots_on_goal"],4)
        self.assertEqual(extract_stats("NBA",[{"statistics":[table("players",["PTS"],["8"]),table("players",["PTS"],["9"],aid="2")]}]),{})
    def test_paired_pregame_targets_only_and_matching_box_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"quotes.sqlite3"
            db=sqlite3.connect(path)
            db.execute("CREATE TABLE prop_quotes(event TEXT,player TEXT,market TEXT,book TEXT,side TEXT,observed TEXT,line REAL,odds REAL)")
            for side in ("Over","Under"):
                for date,line,player in (("2026-01-01T11:00:00+00:00",20.5,"Fixture Player"),("2026-01-01T12:30:00+00:00",30.5,"Fixture Player"),("2026-01-01T11:00:00+00:00",15.5,"Wrong Player")):
                    db.execute("INSERT INTO prop_quotes VALUES (?,?,?,?,?,?,?,?)",("NBA:1",player,"player_points","book",side,date,line,1.9))
            db.execute("INSERT INTO prop_quotes VALUES (?,?,?,?,?,?,?,?)",("NBA:1","Fixture Player","player_points","other","Over","2026-01-01T11:30:00+00:00",35.5,1.9))
            db.commit();db.close()
            g=dict(sport="NBA",id="1",start="2026-01-01T12:00:00Z",event_details=dict(collected_utc="2026-01-01T12:55:00Z",game_clock=dict(state="in",period=2,clock="0:00"),player_statistics=[{"statistics":[table("players",["PTS"],["12"])]}]))
            enrich_live_player_pace({"games":[g]},path)
            rows=g["live_player_pace"]["rows"]
            self.assertEqual(len(rows),1)
            self.assertEqual((rows[0]["current"],rows[0]["line"],rows[0]["projected"],rows[0]["status"]),(12,20.5,24,"ON_PACE_OVER"))

if __name__=="__main__": unittest.main()
