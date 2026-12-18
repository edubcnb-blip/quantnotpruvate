import unittest,tempfile
from pathlib import Path
from datetime import timedelta
import test_player_history
from player_results import ledger,restore_offers,backfill
from player_history import run

class Results(unittest.TestCase):
    def test_cycle(self):
        t=test_player_history.PlayerHistoryTest()
        t.setUp()
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"players.db"
            games=[t.fixture("NBA",i,"basketball",["PTS","MIN"],["20","30"]) for i in range(5)]
            g=t.upcoming("NBA")
            g.update(matchup="A @ B",player_props=[dict(player="Test Athlete",side=s,bookmaker="fixture",line=19.5,market="player_points",updated_utc=t.now.isoformat()) for s in ("Over","Under")])
            out={"games":[g]}
            run({"games":games+[g]},path,t.now)
            rows=ledger(out,[],path,t.now)
            self.assertEqual(rows[0]["selection"],"OVER")
            for q in g["player_props"]:q["line"]=22
            self.assertEqual(ledger(out,rows,path,t.now)[0]["line"],19.5)
            self.assertEqual(ledger(out,[],path,t.now+timedelta(minutes=31)),[])
            final=games[0]
            final.update(id=g["id"],start=g["start"])
            later=t.now+timedelta(hours=6)
            final["event_details"]["final_boxscore_identity"].update(event_id=g["id"],start_utc=g["start"],observed_utc=later.isoformat())
            run({"games":[final]},path,later)
            self.assertEqual(ledger({"games":[]},rows,path,later)[0]["result"],"WIN")
            target={"games":[dict(g,player_props=[],player_props_status="QUOTA_GUARD")],"player_props_health":{}}
            restore_offers(target,out,t.now)
            self.assertEqual(target["player_props_health"]["saved_offers"],2)
