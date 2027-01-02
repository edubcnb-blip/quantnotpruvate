"""Offline contract tests for the odds provider adapter. No secrets or network."""
import os
import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch

from player_props import enrich
from verify_odds_key import verify

NOW = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
START = "2026-12-16T20:00:00Z"

def game(sport="NBA", start=START):
    return {"sport": sport, "start": start, "teams": {
        "home": {"name": "Home Team"}, "away": {"name": "Away Team"}},
        "player_props": [], "player_props_status": "PROVIDER_REQUIRED"}

def event():
    return {"id": "fixture-id", "home_team": "Home Team", "away_team": "Away Team",
            "commence_time": START}

def response(status, data=None):
    result = Mock(status_code=status, ok=status == 200)
    result.json.return_value = data
    return result

class ProviderTests(unittest.TestCase):
    def run_adapter(self, games, responses, key="mock-not-a-real-key"):
        session = Mock()
        session.get.side_effect = responses
        output = {"games": games}
        with patch.dict(os.environ, {"ODDS_API_KEY": key}):
            enrich(output, session=session, now=NOW)
        return output, session

    def test_only_pro_leagues_and_clear_stale_college_offers(self):
        college = [game("NCAAB"), game("NCAAF"), game("NCAAB", "2026-12-15T20:00:00Z"), game("OTHER")]
        for g in college:
            g["player_props"] = [{"player": "Stale fixture"}]
        out, session = self.run_adapter(college + [game("NBA"), game("NHL"), game("NFL")],
            [response(200, []), response(200, []), response(200, [])])
        self.assertEqual(session.get.call_count, 3)
        urls = [c.args[0] for c in session.get.call_args_list]
        self.assertEqual({u.split("/")[-2] for u in urls},
                         {"basketball_nba", "icehockey_nhl", "americanfootball_nfl"})
        self.assertTrue(all(g["player_props_status"] == "UNSUPPORTED_SPORT" and not g["player_props"] for g in out["games"][:4]))
        self.assertTrue(all(g["player_props_status"] == "NO_MATCH" for g in out["games"][4:]))

    def test_college_only_no_requests_even_with_key(self):
        out, session = self.run_adapter([game("NCAAB"), game("NCAAF")], [])
        session.get.assert_not_called()
        self.assertEqual(out["player_props_health"]["offers_count"], 0)

    def test_missing_key_no_requests(self):
        out, session = self.run_adapter([game()], [], key="  ")
        session.get.assert_not_called()
        self.assertEqual(out["games"][0]["player_props_status"], "API_KEY_REQUIRED")
        self.assertEqual(out["player_props_health"]["authentication"], "NOT_CONFIGURED")

    def test_free_only_context_overrides_accidental_key_and_does_not_claim_missing_auth(self):
        with patch.dict(os.environ, {"OMNIQUANT_ODDS_ACCESS":"FREE_ONLY"}):
            out, session = self.run_adapter([game("NBA"),game("NHL"),game("NFL"),game("NCAAB")], [])
        session.get.assert_not_called()
        self.assertEqual(out["player_props_health"]["authentication"],"NOT_CHECKED_FREE_ONLY")
        self.assertEqual(out["player_props_health"]["collection_mode"],"FREE_ONLY")
        self.assertEqual(out["player_props_health"]["offers_count"],0)
        self.assertTrue(all(g["player_props_status"]=="FREE_ONLY_SKIPPED" for g in out["games"][:3]))
        self.assertEqual(out["games"][3]["player_props_status"],"UNSUPPORTED_SPORT")

    def test_rejected_key_stops_all_sports_and_skips_past_games(self):
        out, session = self.run_adapter(
            [game("NBA"), game("NFL"), game("NHL", "2026-12-15T20:00:00Z")],
            [response(401)])
        self.assertEqual(session.get.call_count, 1)
        self.assertEqual([g["player_props_status"] for g in out["games"]],
                         ["ODDS_HTTP_401", "ODDS_HTTP_401", "PREGAME_ONLY"])
        self.assertEqual(out["player_props_health"]["authentication"], "REJECTED")
        self.assertEqual(out["player_props_health"]["offers_count"], 0)
        self.assertNotIn("mock-not-a-real-key", repr(out))

    def test_rate_limit_stops_remaining_games(self):
        out, session = self.run_adapter([game(), game("NBA"), game("NFL")],
            [response(200, [event()]), response(429)])
        self.assertEqual(session.get.call_count, 2)
        self.assertTrue(all(g["player_props_status"] == "ODDS_HTTP_429" for g in out["games"]))

    def test_valid_offer_and_reject_invalid_price(self):
        market = {"key": "player_points", "last_update": START, "outcomes": [
            {"description": "Fixture athlete", "name": "Over", "point": 20.5, "price": 1.91},
            {"description": "Invalid", "name": "Under", "point": 20.5, "price": 0}]}
        payload = {"bookmakers": [{"key": "fixture_book", "markets": [market]}]}
        out, session = self.run_adapter([game()], [response(200, [event()]), response(200, payload)])
        self.assertEqual(session.get.call_count, 2)
        self.assertNotIn("apiKey", session.get.call_args.kwargs["params"])
        self.assertEqual(session.get.call_args.kwargs["headers"], {"x-api-key": "mock-not-a-real-key"})
        self.assertEqual(out["games"][0]["player_props_status"], "CONNECTED")
        self.assertEqual(out["player_props_health"]["offers_count"], 1)
        offer = out["games"][0]["player_props"][0]
        self.assertEqual(offer["decimal_odds"], 1.91)
        self.assertIsNone(offer["model_probability"])
        self.assertIsNone(offer["expected_value"])
        self.assertEqual(offer["mode"], "TRACK_ONLY")

    def test_ambiguous_match_no_odds_request(self):
        out, session = self.run_adapter([game()], [response(200, [event(), dict(event(), id="second")])])
        self.assertEqual(session.get.call_count, 1)
        self.assertEqual(out["games"][0]["player_props_status"], "AMBIGUOUS_MATCH")

    def test_past_only_no_requests(self):
        out, session = self.run_adapter([game(start="2026-12-15T20:00:00Z")], [])
        session.get.assert_not_called()
        self.assertEqual(out["games"][0]["player_props_status"], "PREGAME_ONLY")

    def test_la_clippers_alias_does_not_accept_wrong_team(self):
        from player_props import matching_events, timestamp
        g = game()
        g["teams"]["home"]["name"] = "LA Clippers"
        e = dict(event(), home_team="Los Angeles Clippers")
        self.assertEqual(matching_events(g, [e], timestamp(START)), [e])
        self.assertEqual(matching_events(g, [dict(e, home_team="Los Angeles Lakers")], timestamp(START)), [])

    def test_production_round_robin_buys_one_market_per_league_before_expansion(self):
        import tempfile
        from odds_quota import QuotaSession
        session = Mock()
        def fetch(url, **kwargs):
            if url.endswith("/events"):
                r = response(200, [event()])
            else:
                key = kwargs["params"]["markets"]
                r = response(200, {"bookmakers":[{"key":"fixture","markets":[{"key":key,"outcomes":[{"description":"test","name":"Over","price":1.9}]}]}]})
            r.headers = {"x-requests-remaining":"400"}
            return r
        session.get.side_effect = fetch
        with tempfile.TemporaryDirectory() as root:
            wrapped = QuotaSession(session, "props", root=root, now=NOW)
            out = {"games":[game("NBA"),game("NFL"),game("NHL")]}
            with patch.dict(os.environ, {"ODDS_API_KEY":"mock-key"}), patch("odds_quota.QuotaSession", return_value=wrapped):
                enrich(out, now=NOW)
            self.assertTrue(all(g["player_props_status"] == "CONNECTED" for g in out["games"]))
            paid = [c.args[0].split("/")[5] for c in session.get.call_args_list if c.args[0].endswith("/odds")]
            self.assertEqual(len(set(paid[:3])), 3)
            self.assertEqual(len(paid), 6)
            self.assertEqual(out["player_props_health"]["daily_credits_reserved"], 6)

class KeyHealthTests(unittest.TestCase):
    def test_probe_uses_key_header_and_only_reports_status(self):
        session = Mock()
        session.get.return_value = response(200, [])
        self.assertEqual(verify(session, "mock-not-a-real-key"), ("AUTHENTICATION_ACCEPTED", 0))
        self.assertEqual(session.get.call_args.kwargs["headers"], {"x-api-key": "mock-not-a-real-key"})
        self.assertNotIn("params", session.get.call_args.kwargs)
        session.get.return_value = response(401)
        self.assertEqual(verify(session, "mock-not-a-real-key"), ("ODDS_HTTP_401", 1))

    def test_missing_key_does_not_call_provider(self):
        session = Mock()
        self.assertEqual(verify(session, ""), ("API_KEY_REQUIRED", 1))
        session.get.assert_not_called()


class QuotaCacheTests(unittest.TestCase):
    def test_budget_and_cache_survive_process_restart(self):
        import tempfile
        from odds_quota import QuotaSession
        with tempfile.TemporaryDirectory() as root:
            session=Mock()
            result=response(200, {"bookmakers":[]})
            result.headers={"x-requests-remaining":"400"}
            session.get.return_value=result
            kwargs=dict(params={"regions":"us","markets":"a,b,c,d,e"}, headers={"x-api-key":"mock-secret"})
            url="https://api.the-odds-api.com/v4/sports/test/events/1/odds"
            first=QuotaSession(session,"props",root=root,now=NOW)
            self.assertEqual(first.get(url,**kwargs).status_code,200)
            second=QuotaSession(session,"props",root=root,now=NOW)
            self.assertEqual(second.get(url,**kwargs).status_code,200)
            self.assertEqual(second.get(url.replace("/1/","/2/"),**kwargs).status_code,460)
            self.assertEqual(session.get.call_count,1)
            self.assertNotIn("mock-secret",second.path.read_text())

    def test_catalog_free_and_reserve_blocks_paid(self):
        import tempfile
        from odds_quota import QuotaSession
        with tempfile.TemporaryDirectory() as root:
            session=Mock()
            result=response(200, [])
            result.headers={"x-requests-remaining":"15"}
            session.get.return_value=result
            guard=QuotaSession(session,"totals",root=root,now=NOW)
            self.assertEqual(guard.get("https://api.the-odds-api.com/v4/sports/test/events").status_code,200)
            self.assertEqual(guard.get("https://api.the-odds-api.com/v4/sports/test/events/1/odds",params={"markets":"totals"}).status_code,460)
            self.assertEqual(session.get.call_count,1)

class InPlayTests(unittest.TestCase):
    def test_confirmed_live_separates_fresh_post_start_quote_from_old_quote(self):
        now=datetime(2026,12,16,20,3,tzinfo=timezone.utc)
        g=game()
        g["id"]="42"
        g["teams"]["home"]["id"]="10"
        g["teams"]["away"]["id"]="20"
        g["event_details"]={"collected_utc":now.isoformat(),"game_clock":{"state":"in"},
                            "summary_identity":{"id":"42","start":START,"home":"10","away":"20"}}
        fixture=dict(event(),bookmakers=[{"key":"fixture","markets":[
            {"key":"player_points","last_update":"2026-12-16T20:02:30Z","outcomes":[{"description":"Player A","name":"Over","point":20.5,"price":1.9}]},
            {"key":"player_points","last_update":"2026-12-16T19:55:00Z","outcomes":[{"description":"Player B","name":"Over","point":20.5,"price":1.9}]}]}])
        session=Mock()
        session.get.side_effect=[response(200,[event()]),response(200,fixture)]
        with patch.dict(os.environ,{"ODDS_API_KEY":"mock"}):
            enrich({"games":[g]},session=session,now=now)
        self.assertEqual(g["player_props"],[])
        self.assertEqual(g["live_player_props_status"],"POST_START_QUOTES")
        self.assertEqual([r["player"] for r in g["live_player_props"]],["Player A"])

    def test_live_cache_does_not_reuse_pregame_and_shares_daily_limit(self):
        import tempfile
        from odds_quota import QuotaSession
        with tempfile.TemporaryDirectory() as root:
            session=Mock()
            result=response(200,{"bookmakers":[{}]})
            result.headers={"x-requests-remaining":"400"}
            session.get.return_value=result
            guard=QuotaSession(session,"props",root=root,now=NOW)
            url="https://api.the-odds-api.com/v4/sports/test/events/1/odds"
            params={"markets":"player_points","regions":"us"}
            guard.get(url,params=params)
            guard.get(url,params=params,live=True)
            guard.get(url,params=params,live=True)
            self.assertEqual(session.get.call_count,2)
            self.assertEqual(guard.health()["daily_credits_reserved"],2)

if __name__ == "__main__":
    unittest.main()
