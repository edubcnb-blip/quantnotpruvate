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


    def test_free_only_recovery_preserves_last_actual_offer_without_faking_freshness(self):
        t=test_player_history.PlayerHistoryTest();t.setUp()
        g=t.upcoming("NBA")
        prior=dict(g,player_props=[{"player":"Fixture","market":"player_points","side":"Over","bookmaker":"FixtureBook","line":20.5,"decimal_odds":1.91,"updated_utc":(t.now-timedelta(hours=1)).isoformat()}])
        output={"games":[dict(g,player_props=[],player_props_status="API_KEY_REQUIRED")],"player_props_health":{}}
        restore_offers(output,{"games":[prior]},t.now)
        self.assertEqual(output["games"][0]["player_props_status"],"SAVED")
        row=output["games"][0]["player_props"][0]
        self.assertFalse(row["odds_fresh"])
        self.assertEqual(row["updated_utc"],prior["player_props"][0]["updated_utc"])
        self.assertEqual(output["player_props_health"]["fresh_offer_rows"],0)
        self.assertEqual(output["player_props_health"]["stale_or_unverified_offer_rows"],1)
