"""Deterministic tests for totals projections, settlement and provider safeguards."""
import unittest
import os
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch
from totals_engine import final_segments, espn_totals, provider_totals, make_predictions, grade_prediction, MARKETS, espn_moneylines, american_decimal
from totals_quotes import enrich_total_quotes

NOW=datetime(2026,12,16,12,tzinfo=timezone.utc)
START=(NOW+timedelta(hours=4)).isoformat()

def team(values, score=None):
    return {"score":sum(values) if score is None else score,
            "linescores":[{"period":i+1,"value":v} for i,v in enumerate(values)]}

def game(sport, **extra):
    return {"sport":sport,"event_id":"fixture-game","date":START,"home_id":"H","away_id":"A",
            "home":"Home","away":"Away","total_markets":[],**extra}

def history(sport, market_values):
    return [{"sport":sport,"event_id":str(i),"date":(NOW-timedelta(days=i+2)).isoformat(),
             "home_id":"H","away_id":"A",**market_values} for i in range(3)]

class TotalsTests(unittest.TestCase):
    def test_segments_for_all_leagues(self):
        for sport in ("NBA","NFL","NCAAF"):
            vals=final_segments(sport,team([10,20,30,40]),team([1,2,3,4]))
            self.assertEqual(vals,{"totals":110,"totals_h1":33,"totals_h2":77})
        self.assertEqual(final_segments("NCAAB",team([35,40]),team([30,45])),
                         {"totals":150,"totals_h1":65,"totals_h2":85})
        self.assertEqual(final_segments("NHL",team([1,2,0]),team([0,1,1])),
                         {"totals":5,"totals_p1":1,"totals_p2":3,"totals_p3":1})

    def test_never_infer_missing_segments(self):
        self.assertEqual(final_segments("NBA",{"score":100},{"score":110}),{"totals":210})
        self.assertEqual(final_segments("NCAAB",team([10,20],score=5),team([10,20],score=5)),{"totals":10})

    def test_espn_full_and_explicit_segment_only(self):
        quotes=espn_totals("NCAAB",[{"overUnder":140.5,"details":"HOME -4.5","homeTeamOdds":{"moneyLine":-200}},
                                   {"market_key":"totals_h1","overUnder":65.5},
                                   {"market_key":"spreads","overUnder":5.5}])
        self.assertEqual([q["market"] for q in quotes],["totals","totals_h1"])
        self.assertNotIn("moneyLine",repr(quotes))
        self.assertIsNone(quotes[0]["decimal_odds_over"])

    def test_observed_espn_price_pair_and_moneyline(self):
        quote={"provider":{"name":"FixtureBook"},"overUnder":213.5,
               "total":{"over":{"close":{"line":"o213.5","odds":"-110"},"open":{"line":"o220.5","odds":"+110"}},
                        "under":{"close":{"line":"u213.5","odds":"+102"}}},
               "moneyline":{"home":{"close":{"odds":"+180"}},"away":{"close":{"odds":"-216"}}}}
        row=espn_totals("NBA",[quote],NOW.isoformat())[0]
        self.assertAlmostEqual(row["decimal_odds_over"],1+100/110)
        self.assertEqual(row["decimal_odds_under"],2.02)
        ml=espn_moneylines([quote],NOW.isoformat())[0]
        self.assertEqual(ml["decimal_odds_home"],2.8)
        self.assertAlmostEqual(ml["decimal_odds_away"],1+100/216)
        self.assertEqual(ml["timestamp_basis"],"SCOREBOARD_OBSERVATION")
        quote["homeTeamOdds"]={"team":{"id":"H"}}
        quote["awayTeamOdds"]={"team":{"id":"A"}}
        self.assertEqual(len(espn_moneylines([quote],NOW.isoformat(),home_id="H",away_id="A")),1)
        self.assertEqual(espn_moneylines([quote],NOW.isoformat(),home_id="A",away_id="H"),[])
        quote["homeTeamOdds"]=[]
        self.assertEqual(espn_moneylines([quote],NOW.isoformat(),home_id="H",away_id="A"),[])
        quote["total"]["under"]["close"]["line"]="u212.5"
        self.assertIsNone(espn_totals("NBA",[quote],NOW.isoformat())[0]["decimal_odds_over"])
        quote["moneyline"]["away"]["close"]["odds"]="1.5"
        self.assertEqual(espn_moneylines([quote],NOW.isoformat()),[])
        for invalid in (None,True,"PK","0","-99",1.9,"+99999999999999999999"):
            self.assertIsNone(american_decimal(invalid))

    def test_newer_line_only_cannot_hide_fresh_price(self):
        free={"market":"totals","line":95.5,"source":"ESPN scoreboard","bookmaker":"fixture","observed_utc":NOW.isoformat()}
        priced={"market":"totals","line":96.5,"source":"The Odds API","bookmaker":"other","updated_utc":(NOW-timedelta(minutes=5)).isoformat(),"decimal_odds_over":1.95,"decimal_odds_under":1.91}
        rows=make_predictions([game("NBA",total_markets=[free,priced])],history("NBA",{"totals":100}),NOW)
        self.assertEqual(rows[0]["line"],96.5)
        self.assertEqual(rows[0]["decimal_odds"],1.95)
        priced.update(updated_utc=(NOW-timedelta(minutes=31)).isoformat())
        row=make_predictions([game("NBA",total_markets=[free,priced])],history("NBA",{"totals":100}),NOW)[0]
        self.assertEqual(row["line"],95.5)
        self.assertIsNone(row["decimal_odds"])

    def test_final_verification_does_not_skip_unpriced_line(self):
        import tempfile
        report=datetime(2026,12,16,17,tzinfo=timezone.utc)
        start=(report+timedelta(hours=4)).isoformat()
        fixture={"id":"fixture","home_team":"Home","away_team":"Away","commence_time":start}
        catalog=Mock(status_code=200,ok=True,headers={});catalog.json.return_value=[fixture]
        odds=Mock(status_code=200,ok=True,headers={});odds.json.return_value=dict(fixture,bookmakers=[{"title":"FixtureBook","markets":[{"key":"totals","last_update":report.isoformat(),"outcomes":[{"name":"Over","point":100.5,"price":1.9},{"name":"Under","point":100.5,"price":1.9}]}]}])
        session=Mock();session.get.side_effect=[catalog,odds]
        g=game("NBA",date=start,total_markets=[{"market":"totals","line":100.5,"source":"ESPN scoreboard","observed_utc":report.isoformat()}])
        with tempfile.TemporaryDirectory() as root:
            health=enrich_total_quotes([g],session,report,key="fixture",max_events=1,quota_root=root,final_verification=True)
        self.assertEqual(health["fresh_provider_pairs"],1)
        self.assertEqual(session.get.call_args.kwargs["params"]["markets"],"totals")
        self.assertEqual(g["total_markets"][-1]["decimal_odds_over"],1.9)

    def test_delayed_windows_and_bounded_cache_refresh(self):
        import tempfile
        from verification_policy import verification_limit
        from odds_quota import QuotaSession
        first=datetime(2026,12,16,17,tzinfo=timezone.utc)
        self.assertEqual(verification_limit(first-timedelta(hours=1),"totals"),0)
        self.assertEqual(verification_limit(first+timedelta(hours=1),"totals"),2)
        self.assertEqual(verification_limit(first+timedelta(hours=3),"totals"),5)
        self.assertEqual(verification_limit(first+timedelta(hours=7),"totals"),8)
        self.assertEqual(verification_limit(first+timedelta(hours=11),"totals"),0)
        session=Mock()
        response=Mock(status_code=200,ok=True,headers={"x-requests-remaining":"100"})
        response.json.return_value={"bookmakers":[{}]}
        session.get.return_value=response
        url="https://api.the-odds-api.com/v4/sports/test/events/1/odds"
        kwargs={"params":{"regions":"us","markets":"totals","oddsFormat":"decimal"}}
        with tempfile.TemporaryDirectory() as root:
            QuotaSession(session,"totals",root=root,now=first,final_verification=True).get(url,**kwargs)
            QuotaSession(session,"totals",root=root,now=first+timedelta(hours=1),final_verification=True).get(url,**kwargs)
            self.assertEqual(session.get.call_count,1)
            g=QuotaSession(session,"totals",root=root,now=first+timedelta(hours=2),final_verification=True)
            g.get(url,**kwargs);g.get(url,**kwargs)
            self.assertEqual(session.get.call_count,2)
            self.assertEqual(g.health()["daily_credits_reserved"],2)

    def test_provider_paired_totals_and_no_player_or_spread(self):
        market={"key":"totals_h1","outcomes":[{"name":"Over","point":70.5,"price":1.9},
                 {"name":"Under","point":70.5,"price":1.95},{"name":"Over","point":71.5,"price":2.0}]}
        rows=provider_totals("NBA",{"bookmakers":[{"title":"FixtureBook","markets":[market,dict(market,key="spreads"),dict(market,key="player_points")]}]})
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["line"],70.5)
        self.assertEqual(rows[0]["decimal_odds_under"],1.95)

    def test_real_line_only_and_scope(self):
        for sport,market_set in MARKETS.items():
            h=history(sport,{k:100 for k in market_set})
            g=game(sport,total_markets=[{"market":"totals","line":95.5,"source":"ESPN scoreboard","bookmaker":"fixture","observed_utc":NOW.isoformat()}])
            rows=make_predictions([g],h,NOW)
            self.assertEqual({r["market"] for r in rows},set(market_set))
            self.assertEqual(rows[0]["selection"],"OVER")
            self.assertTrue(all(r["line"] is None and r["selection"] is None for r in rows[1:]))
            self.assertEqual(rows[0]["projected_total"],100)
            self.assertNotIn("predicted_winner",rows[0])

    def test_cutoff_and_missing_history(self):
        recent=history("NBA",{"totals":220})
        recent[0]["date"]=(NOW-timedelta(hours=10)).isoformat()
        rows=make_predictions([game("NBA")],recent,NOW)
        self.assertIsNone(rows[0]["projected_total"])
        self.assertEqual(rows[0]["status"],"INSUFFICIENT_HISTORY")

    def test_research_settlement_and_push(self):
        row={"market":"totals_h1","selection":"OVER","line":65}
        self.assertEqual(grade_prediction(row,{"totals_h1":65}),"PUSH")
        self.assertEqual(grade_prediction(row,{"totals_h1":66}),"WIN")
        self.assertEqual(grade_prediction(row,{"totals_h1":64}),"LOSS")
        self.assertIsNone(grade_prediction(row,{"totals":140}))
        self.assertIsNone(grade_prediction(dict(row,market="totals_h2"),{"totals_h2":70}))

    def test_second_half_projection_no_unverified_settlement_lean(self):
        rows=make_predictions([game("NCAAB",total_markets=[{"market":"totals_h2","line":60.5,"source":"ESPN scoreboard","observed_utc":NOW.isoformat()}])],history("NCAAB",{"totals_h2":70}),NOW)
        row=next(r for r in rows if r["market"]=="totals_h2")
        self.assertEqual(row["projected_total"],70)
        self.assertIsNone(row["selection"])
        self.assertEqual(row["status"],"SECOND_HALF_RULES_UNVERIFIED")

    def test_free_only_context_blocks_explicit_key_without_claiming_not_configured(self):
        session=Mock()
        with patch.dict(os.environ, {"OMNIQUANT_ODDS_ACCESS":"FREE_ONLY"}):
            result=enrich_total_quotes([game("NBA")],session,NOW,key="fixture",max_events=1)
        session.get.assert_not_called()
        self.assertEqual(result["status"],"FREE_ONLY_SKIPPED")
        self.assertEqual(result["collection_mode"],"FREE_ONLY")
        self.assertEqual(result["event_requests"],0)

    def test_no_provider_calls_without_explicit_budget_or_key(self):
        session=Mock()
        self.assertEqual(enrich_total_quotes([game("NCAAB")],session,NOW,key="fixture",max_events=0)["status"],"DISABLED_QUOTA_GUARD")
        self.assertEqual(enrich_total_quotes([game("NCAAB")],session,NOW,key="",max_events=1)["status"],"NOT_CONFIGURED")
        session.get.assert_not_called()

    def test_provider_cap_and_college_totals_not_player_props(self):
        session=Mock()
        catalog=Mock(status_code=200,ok=True)
        catalog.json.return_value=[{"id":"fixture","home_team":"Home","away_team":"Away","commence_time":START}]
        offers=Mock(status_code=200,ok=True)
        offers.json.return_value={"bookmakers":[]}
        session.get.side_effect=[catalog,offers]
        games=[game("NCAAB"),game("NCAAF")]
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            result=enrich_total_quotes(games,session,NOW,key="fixture",max_events=1,quota_root=root)
        self.assertEqual(result["event_requests"],1)
        self.assertEqual(session.get.call_count,2)
        self.assertEqual(session.get.call_args.kwargs["params"]["markets"],"totals,totals_h1,totals_h2")
        self.assertNotIn("player_",session.get.call_args.kwargs["params"]["markets"])
        self.assertEqual(session.get.call_args.kwargs["headers"],{"x-api-key":"fixture"})

if __name__=="__main__":
    unittest.main()
