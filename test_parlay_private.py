import unittest
from datetime import datetime, timezone
from copy import deepcopy
from parlay_private import private_fallback, request_board
from unittest.mock import Mock

class TestPrivateFallback(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,18,23,tzinfo=timezone.utc)
        self.g={"id":"1","sport":"NBA","start":"2026-12-19T00:00:00Z","teams":{"home":{"name":"Home"},"away":{"name":"Away"}},"total_markets":[],"player_props":[]}
        self.row={"id":"p","sport_key":"basketball_nba","home_team":"Home","away_team":"Away","commence_time":"2026-12-19T00:10:00Z","bookmakers":[{"key":"book","last_update":"2026-12-18T22:55:00Z","markets":[{"key":"totals","outcomes":[{"name":"Over","point":210.5,"price":1.9},{"name":"Under","point":210.5,"price":1.9}]}]}]}
        self.prop={"event_id":"p","period":"FULL","player":"Player","market_key":"player_points","line":20.5,"over_price":-110,"under_price":-110,"last_update":"2026-12-18T22:55:00Z"}
    def run_fallback(self): return private_fallback([self.g],{"NBA":[self.row]},{"NBA":[self.prop]},self.now)
    def test_missing_only(self):
        before=deepcopy(self.g)
        self.assertEqual(self.run_fallback()["NBA/1"]["totals"][0]["line"],210.5)
        self.assertEqual(len(self.run_fallback()["NBA/1"]["player_props"]),1)
        self.assertEqual(self.g,before)
        self.g["total_markets"]=[{"market":"totals","line":210,"decimal_odds_over":1.9,"decimal_odds_under":1.9}]
        self.g["player_props"]=[{"present":True}]
        self.assertEqual(self.run_fallback(),{})
    def test_mismatch(self):
        self.row["away_team"]="Other"
        self.assertEqual(self.run_fallback(),{})
    def test_stale_and_wrong_period(self):
        self.row["bookmakers"][0]["last_update"]="2026-12-18T21:00:00Z"
        self.prop["period"]="1H"
        self.assertEqual(self.run_fallback(),{})
    def test_no_late_data(self):
        self.g["start"]="2026-12-18T22:00:00Z"
        self.assertEqual(self.run_fallback(),{})
    def test_ambiguous(self):
        self.assertEqual(private_fallback([self.g],{"NBA":[self.row,self.row]},{},self.now),{})
    def test_auth_rejection(self):
        s=Mock();s.get.return_value.status_code=401
        self.assertEqual(request_board("NBA",key="dummy",session=s),(None,"HTTP_401"))
        self.assertFalse(s.get.call_args.kwargs["allow_redirects"])
    def test_no_college_props(self):
        with self.assertRaises(ValueError): request_board("NCAAB",key="dummy",session=Mock(),props=True)

if __name__=="__main__": unittest.main()
