import unittest
from datetime import datetime,timezone,timedelta
from nba_pregame_parity import audit,parse_schedule,record_key,utc
NOW=datetime(2026,12,30,7,35,tzinfo=timezone.utc)
def fixture():
    start=(NOW+timedelta(hours=5)).isoformat()
    status={"type":{"state":"pre","completed":False}}
    teams=[{"homeAway":"home","team":{"id":"1","displayName":"Home"}},{"homeAway":"away","team":{"id":"2","displayName":"Away"}}]
    event={"id":"123","date":start,"status":status,"competitions":[{"id":"123","date":start,"status":status,"competitors":teams}]}
    row=dict(sport="NBA",event_id="123",start_utc=start,home_id="1",away_id="2",home="Home",away="Away")
    f=dict(row,prediction_utc=NOW.isoformat(),status="RESEARCH_FORECAST",predicted_winner="Home",raw_home_probability=.6,raw_away_probability=.4)
    e=dict(row,last_5_win_pct=.5,home_stats={"last_5_win_pct":.5,"last_10_win_pct":.5},away_stats={"last_5_win_pct":.5,"last_10_win_pct":.5})
    return event,f,e

class TestParity(unittest.TestCase):
    def test_found_even_without_rich_feed(self):
        event,f,e=fixture()
        r=audit([{"events":[event]}],{"predictions":[f]},{"games":[e]},{"games":[]},{"predictions":[]},NOW)
        self.assertEqual(r["counts"]["valid_winner_forecasts"],1)
        self.assertEqual(r["counts"]["rich_sports_feed_exact_match"],0)
        self.assertEqual(r["counts"]["recent_form_both_teams"],1)
    def test_missing_prediction_keeps_game(self):
        event,_,e=fixture()
        r=audit([{"events":[event]}],{"predictions":[]},{"games":[e]},{"games":[]},{"predictions":[]},NOW)
        self.assertEqual(r["games"][0]["status"],"MISSING_FORECAST")
        self.assertIsNone(r["games"][0]["winner"])
    def test_rescheduled_refuses_stale_pick(self):
        event,f,e=fixture()
        f["start_utc"]=(NOW+timedelta(hours=6)).isoformat()
        r=audit([{"events":[event]}],{"predictions":[f]},{"games":[e]},{"games":[]},{"predictions":[]},NOW)
        self.assertEqual(r["games"][0]["status"],"IDENTITY_OR_DUPLICATE_REVIEW")
    def test_wrong_team_refuses(self):
        event,f,e=fixture();f["home_id"]="3"
        r=audit([{"events":[event]}],{"predictions":[f]},{"games":[e]},{"games":[]},{"predictions":[]},NOW)
        self.assertEqual(r["counts"]["valid_winner_forecasts"],0)
    def test_duplicate_fixtures_conflict(self):
        import copy
        a,_,_=fixture();b=copy.deepcopy(a)
        b["date"]=(NOW+timedelta(hours=7)).isoformat();b["competitions"][0]["date"]=b["date"]
        rows,conflicts,invalid=parse_schedule([{"events":[a,b]}],NOW)
        self.assertEqual(rows,{})
        self.assertEqual(conflicts,["123"])
    def test_duplicate_exact_fixtures_are_one(self):
        a,_,_=fixture();rows,conflicts,invalid=parse_schedule([{"events":[a,a]}],NOW)
        self.assertEqual(len(rows),1);self.assertEqual(conflicts,[])
    def test_invalid_future_probabilities_no_guess(self):
        a,f,e=fixture();f["raw_home_probability"]=float("nan")
        r=audit([{"events":[a]}],{"predictions":[f]},{"games":[e]},{"games":[]},{"predictions":[]},NOW)
        self.assertEqual(r["counts"]["valid_winner_forecasts"],0)
    def test_missing_line_never_fabricated(self):
        a,f,e=fixture();t=dict(f,market="totals",projected_total=222.2,line=None,decimal_odds=None)
        r=audit([{"events":[a]}],{"predictions":[f]},{"games":[e]},{"games":[]},{"predictions":[t]},NOW)
        self.assertEqual(r["counts"]["totals_projected"],1);self.assertEqual(r["counts"]["totals_line_available"],0)
if __name__=="__main__":unittest.main()
