"""Offline dashboard interaction regression; requires Python playwright + Chromium."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import os
import json
import re
import subprocess
import unittest
from playwright.sync_api import sync_playwright

HTML = Path(__file__).parent / "public/index.html"
ORIGIN = "http://omniquant.test"
def iso(dt):
    return dt.isoformat().replace("+00:00", "Z")

class DashboardTest(unittest.TestCase):
    def test_live_feed_adapter(self):
        subprocess.run(["node","--test",str(HTML.parent.parent/"test_live_feed.mjs")], check=True)

    def test_public_worker_routes_match_allowlist(self):
        root=HTML.parent.parent
        config=json.loads((root/"wrangler.jsonc").read_text())
        worker=(root/"src/public-data-worker.mjs").read_text()
        allowlist=json.loads(re.search(r"const PUBLIC_FILES = new Set\((\[.*?\])\);",worker).group(1))
        private_routes={"/private", "/api/private-markets"}
        self.assertEqual(set(config["assets"]["run_worker_first"]),set(allowlist)|{"/api/live-feed"}|private_routes)
        self.assertTrue(private_routes.isdisjoint(allowlist))
        self.assertIn('url.pathname === "/private" || url.pathname === "/api/private-markets"',worker)
        subprocess.run(["node",str(root/"src/test-private-desk.mjs")],check=True)
        self.assertIn("/outcome_predictions.json",allowlist)
        self.assertIn("/daily_reports.json",allowlist)

    def test_nba_pregame_read_only_audit_and_detail_harness(self):
        root=HTML.parent.parent
        subprocess.run(["node","--test",str(root/"test_pregame_details.mjs")],check=True)
        subprocess.run(["python","-m","unittest","discover","-s",str(root/"research"),
                        "-p","test_nba_pregame_parity.py"],check=True)

    def test_pregame_details_fall_back_to_exact_future_stats(self):
        """Prediction slate can exist even while richer sports feed has yesterday's finals."""
        now=datetime.now(timezone.utc)
        start=iso(now+timedelta(hours=8))
        g=dict(sport="NBA",id="future1",home="Home Future",away="Away Future",
               home_id="100",away_id="200",start_utc=start,state="pre")
        r=dict(sport="NBA",event_id="future1",home=g["home"],away=g["away"],
               home_id="100",away_id="200",start_utc=start,prediction_utc=iso(now),
               model_version="test",model="LR",status="RESEARCH_FORECAST",predicted_winner=g["home"],
               raw_home_probability=.6,raw_away_probability=.4,
               home_sample=35,away_sample=32,home_win_pct=.6,away_win_pct=.4,home_avg_margin=4,away_avg_margin=-2)
        h=dict(sport="NBA",event_id="future1",home=g["home"],away=g["away"],
               home_id="100",away_id="200",date=start,scoreboard_context={"venue":"Verified Arena"},
               total_markets=[{"market":"totals","line":221.5}],
               home_stats=dict(games=35,avg_scored=115.0,avg_allowed=110.0,last_5_win_pct=.8,
                               last_10_win_pct=.6,home_win_pct=.7,hours_since_last_start=48.0),
               away_stats=dict(games=32,avg_scored=109.0,avg_allowed=113.0,last_5_win_pct=.4,
                               last_10_win_pct=.5,away_win_pct=.3,hours_since_last_start=24.0))
        # Same provider ID but old start — do not use its stale venue or numbers.
        stale=dict(sport="NBA",id="future1",start=iso(now+timedelta(hours=1)),venue="Wrong stale arena",
                   teams={"home":{"id":"100","name":g["home"],"statistics":{"status":"CONNECTED","points_for":999}},
                          "away":{"id":"200","name":g["away"],"statistics":{"status":"CONNECTED","points_for":999}}})
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"),headless=True,args=["--no-sandbox"])
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
            def route(req):
                url=req.request.url
                if url.endswith(("/redesign.css","/command.js")):req.fulfill(path=str(HTML.parent/url.rsplit("/",1)[1]))
                elif url==ORIGIN+"/":req.fulfill(content_type="text/html",body=HTML.read_text())
                elif "/api/dashboard" in url or "/api/live-feed" in url:
                    req.fulfill(json={"health":{"connected":5,"total_feeds":5,"updated_utc":iso(now)},
                                      "total_games":1,"upcoming_games":[g],"live_games":[],"completed_games":[]},
                                headers={"Access-Control-Allow-Origin":"*"})
                elif url.endswith("/sports.json"):req.fulfill(json={"updated_utc":iso(now),"games":[stale]})
                elif url.endswith("/expanded_stats.json"):req.fulfill(json={"generated_utc":iso(now),"games":[h]})
                elif url.endswith("/outcome_predictions.json"):req.fulfill(json={
                    "generated_utc":iso(now),"scope":"TEAM_OUTCOME_RESEARCH","mode":"TRACK_ONLY",
                    "calibrated":False,"predictions":[r],"results":[],"locked_results":[]})
                elif url.endswith("/model_predictions.json"):req.fulfill(json={
                    "generated_utc":iso(now),"market_scope":"GAME_TOTALS_ONLY","predictions":[]})
                else:req.fulfill(status=404)
            page.route("**/*",route);page.goto(ORIGIN+"/")
            page.wait_for_function("historical.length===1 && expanded.length===1 && outcomeSnapshot?.predictions?.length===1")
            self.assertTrue(page.evaluate("matchPregameRecord("+json.dumps(g)+","+json.dumps(h)+")"))
            self.assertFalse(page.evaluate("matchPregameRecord("+json.dumps(g)+","+json.dumps(stale)+")"))
            changed=dict(h,home_id="999")
            self.assertFalse(page.evaluate("matchPregameRecord("+json.dumps(g)+","+json.dumps(changed)+")"))
            page.locator("#viewNav").get_by_role("button",name="Predictions",exact=True).tap()
            card=page.locator("#outcomes article").filter(has_text="Home Future")
            card.first.wait_for();card.locator("details > summary").first.tap()
            for label in ("Last 5 win rate","Last 10 win rate","Venue win rate","Hours since last recorded start",
                          "Recorded game total: 221.5","Injury report not yet verified."):
                self.assertIn(label,card.inner_text())
            self.assertNotIn("999",card.inner_text());self.assertNotIn("Wrong stale arena",card.inner_text())
            # Build the expandable section in isolation to avoid navigation timing.
            data=page.evaluate("""g=>{const b=document.createElement("div");sections(b,g,"fixture");document.body.append(b);
              const overview=b.querySelector("details");overview.open=true;overview.dispatchEvent(new Event("toggle"));
              return {labels:Array.from(b.querySelectorAll("summary")).map(x=>x.textContent),text:b.innerText};}""",g)
            self.assertIn("Sportsbook totals",data["labels"])
            self.assertFalse(any(x.startswith(("Live team box score","Player statistics","Game leaders")) for x in data["labels"]))
            self.assertNotIn("Wrong stale arena",data["text"])
            self.assertFalse(errors,errors)
            browser.close()

    def test_live_pace_summary_player_target_and_polling(self):
        now=datetime.now(timezone.utc)
        started=iso(now-timedelta(hours=1))
        games=[
            dict(sport="NBA",id="live1",home="Home NBA",away="Away NBA",start_utc=started,period=2,clock="0:00",home_score=58,away_score=52,state="in"),
            dict(sport="NHL",id="live2",home="Home NHL",away="Away NHL",start_utc=started,period=2,clock="10:00",home_score=1,away_score=1,state="in"),
            dict(sport="NFL",id="live3",home="Home NFL",away="Away NFL",start_utc=started,period=1,clock="14:00",home_score=0,away_score=0,state="in"),
            dict(sport="NCAAB",id="live4",home="Home CBB",away="Away CBB",start_utc=started,period=2,clock="15:00",home_score=50,away_score=40,state="in"),
            dict(sport="NCAAF",id="live5",home="Home CFB",away="Away CFB",start_utc=started,period=5,clock="5:00",home_score=31,away_score=31,state="in"),
        ]
        expanded=[dict(sport=g["sport"],id=g["id"],start=started,teams={"home":{"name":g["home"]},"away":{"name":g["away"]}},
                       total_markets=[dict(market="totals",line=line)] if line is not None else [],player_props=[]) for g,line in zip(games,[232.5,5.5,40.5,None,60.5])]
        games[0]["live_players"]={"observed_utc":iso(now),"period":2,"clock":"0:00","status":"CONNECTED","rows":[{"id":"1","player":"Fixture Player","team":"Home NBA","stats":{"player_points":12}}]}
        expanded[0]["live_player_pace"]={"observed_utc":iso(now),"period":2,"clock":"0:00","rows":[{"player":"Fixture Player","market":"player_points","current":12,"line":20.5,"projected":24,"status":"ON_PACE_OVER","target_observed_utc":iso(now-timedelta(hours=2))}]}
        count=0
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"),headless=True,args=["--no-sandbox"])
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[]
            page.on("pageerror",lambda error: errors.append(str(error)))
            def route(r):
                nonlocal count
                url=r.request.url
                if url.endswith(("/redesign.css","/command.js")): r.fulfill(path=str(HTML.parent/url.rsplit("/",1)[1]))
                elif url==ORIGIN+"/": r.fulfill(content_type="text/html",body=HTML.read_text())
                elif "/api/dashboard" in url:
                    count+=1
                    r.fulfill(json={"health":{"connected":5,"total_feeds":5,"updated_utc":iso(now)},"total_games":len(games),"upcoming_games":[],"live_games":games,"completed_games":[]},headers={"Access-Control-Allow-Origin":"*"})
                elif url.endswith("/sports.json"): r.fulfill(json={"updated_utc":iso(now),"games":expanded,"player_history_health":{"status":"RESEARCH_ONLY","history_by_sport":{"NBA":{"events":5}}}})
                elif url.endswith("/expanded_stats.json"): r.fulfill(json={"generated_utc":iso(now),"games":[]})
                elif url.endswith("/model_predictions.json"): r.fulfill(json={"generated_utc":iso(now),"market_scope":"GAME_TOTALS_ONLY","predictions":[]})
                elif url.endswith("/outcome_predictions.json"): r.fulfill(json={"generated_utc":iso(now),"scope":"TEAM_OUTCOME_RESEARCH","calibrated":False,"predictions":[],"results":[]})
                else: r.fulfill(status=404)
            page.route("**/*",route)
            page.goto(ORIGIN+"/")
            page.locator("#viewNav").get_by_role("button",name="Live Games",exact=True).tap()
            cards=page.locator("#live article")
            cards.first.wait_for()
            nba=cards.filter(has_text="Home NBA")
            nba.get_by_text("On pace for UNDER",exact=True).wait_for()
            self.assertIn("Projected regulation: 220.0"," ".join(nba.inner_text().split()))
            self.assertIn("Actual pace: 4.58 points/min"," ".join(nba.inner_text().split()))
            self.assertIn("Pace difference: -0.26 points/min"," ".join(nba.inner_text().split()))
            cells=nba.locator(".pace-metrics > div")
            self.assertIn("Actual pace", cells.nth(0).inner_text())
            self.assertIn("Projected pace (line)", cells.nth(1).inner_text())
            self.assertEqual(cells.nth(0).bounding_box()["y"], cells.nth(1).bounding_box()["y"])
            self.assertIn("Projected pace (line): 4.84 points/min"," ".join(nba.inner_text().split()))
            self.assertIn("Actual pace: 0.07 goals/min"," ".join(cards.filter(has_text="Home NHL").inner_text().split()))
            self.assertIn("Actual pace: N/A"," ".join(cards.filter(has_text="Home CFB").inner_text().split()))
            self.assertIn("Difference: -12.5"," ".join(nba.inner_text().split()))
            self.assertIn("Needed to exceed: 123 points",nba.inner_text())
            self.assertIn("On pace for UNDER",cards.filter(has_text="Home NHL").inner_text())
            self.assertIn("Too early for pace",cards.filter(has_text="Home NFL").inner_text())
            self.assertIn("Live pace · line unavailable",cards.filter(has_text="Home CBB").inner_text())
            self.assertIn("Overtime · regulation pace ended",cards.filter(has_text="Home CFB").inner_text())
            nba.locator("summary").first.tap()
            nba.get_by_text("Player target pace",exact=True).tap()
            self.assertIn("Points: 12 · Recorded pregame target 20.5 · Game-clock projection 24.0",nba.inner_text())
            prior=count
            games[0].update(period=3,clock="6:00",home_score=85,away_score=75)
            nba.get_by_text("On pace for OVER",exact=True).wait_for(timeout=10000)
            self.assertGreater(count,prior)
            self.assertIn("Projected regulation: 256.0"," ".join(nba.inner_text().split()))
            self.assertTrue(nba.locator("details").first.evaluate("(e)=>e.open"))
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            self.assertEqual(errors,[])
            browser.close()

    def test_portland_live_market_manual_refresh_and_expiry(self):
        now=datetime.now(timezone.utc)
        started=iso(now-timedelta(hours=1))
        game=dict(sport="NBA",id="portland_fixture",home="Indiana Pacers",away="Portland Trail Blazers",
                  start_utc=started,period=3,clock="1:34",home_score=72,away_score=80,state="in")
        reference=dict(sport="NBA",id=game["id"],start=started,teams={"home":{"name":game["home"]},"away":{"name":game["away"]}},
                       total_markets=[dict(market="totals",line=227.5)])
        count=0
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"),headless=True,args=["--no-sandbox"])
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[]
            page.on("pageerror",lambda error:errors.append(str(error)))
            def route(r):
                nonlocal count
                url=r.request.url
                if url==ORIGIN+"/":r.fulfill(content_type="text/html",body=HTML.read_text())
                elif "/api/live-feed" in url:
                    count+=1
                    r.fulfill(json={"health":{"connected":5,"total_feeds":5,"updated_utc":iso(now),"source":"Fixture free feed"},"total_games":1,"upcoming_games":[],"live_games":[game],"completed_games":[]})
                elif url.endswith("/sports.json"):r.fulfill(json={"games":[reference],"updated_utc":iso(now)})
                elif url.endswith("/expanded_stats.json"):r.fulfill(json={"games":[]})
                elif url.endswith("/model_predictions.json"):r.fulfill(json={"market_scope":"GAME_TOTALS_ONLY","predictions":[]})
                elif url.endswith("/outcome_predictions.json"):r.fulfill(json={"predictions":[]})
                elif url.endswith("/daily_reports.json"):r.fulfill(json={"reports":[]})
                else:r.fulfill(status=404)
            page.route("**/*",route)
            page.goto(ORIGIN+"/")
            page.locator("#viewNav").get_by_role("button",name="Live Games",exact=True).tap()
            card=page.locator("#live article").first
            card.get_by_text("In-play line not available",exact=True).wait_for()
            self.assertIn("Projected regulation: 211.9"," ".join(card.inner_text().split()))
            card.get_by_text("Recorded scoreboard line",exact=False).wait_for()
            card.locator("summary").first.tap()
            card.get_by_text("Live sportsbook markets / manual entry",exact=True).tap()
            form=card.locator("form")
            for name,value in [("line","215.5"),("over","-110"),("under","-120"),("away_ml","-700"),("home_ml","425")]:
                form.locator(f"input[name={name}]").fill(value)
            form.get_by_role("button",name="Save live quote").tap()
            card.get_by_text("Live market",exact=True).wait_for(timeout=10000)
            self.assertIn("Live difference: -3.6"," ".join(card.inner_text().split()))
            self.assertIn("Recorded difference: -15.6"," ".join(card.inner_text().split()))
            self.assertIn("-700 / +425",card.inner_text())
            self.assertIn("-110",card.inner_text())
            self.assertIn("-120",card.inner_text())
            self.assertTrue(card.locator(".team-score").first.evaluate("(e)=>getComputedStyle(e).whiteSpace==='nowrap'"))
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            page.locator("#autoRefresh").tap()
            prior=count
            page.locator("#manualRefresh").tap()
            page.wait_for_function("document.getElementById('refreshStatus').textContent.includes('Feed check complete')")
            self.assertGreater(count,prior)
            # A stale manual quote cannot replace a newer explicitly live provider quote.
            page.evaluate("manualMarkets.values().next().value.observed_utc = new Date(Date.now()-180000).toISOString(); manualRevision++; renderAll()")
            card.get_by_text("In-play line not available",exact=True).wait_for(timeout=10000)
            game["period_scores"]={"home":[25,30,17],"away":[30,30,20]}
            game["live_market"]={"line":216.5,"over":-105,"under":-115,"source":"Fixture live provider","observed_utc":iso(now)}
            page.locator("#manualRefresh").tap()
            card.get_by_text("Live market",exact=True).wait_for(timeout=10000)
            self.assertIn("Live difference: -4.6"," ".join(card.inner_text().split()))
            page.locator("#marketNav").get_by_role("button",name="First half",exact=True).tap()
            card.get_by_text("Segment complete",exact=True).wait_for()
            self.assertIn("Current total: 115 points"," ".join(card.inner_text().split()))
            self.assertNotIn("216.5",card.locator(".match-summary").inner_text())
            page.locator("#marketNav").get_by_role("button",name="Second half (regulation)",exact=True).tap()
            card.get_by_text("Live pace · line unavailable",exact=True).wait_for()
            self.assertIn("Current total: 37 points"," ".join(card.inner_text().split()))
            self.assertNotIn("Projected regulation",card.locator(".match-summary").inner_text())
            self.assertNotIn("216.5",card.locator(".match-summary").inner_text())
            page.locator("#marketNav").get_by_role("button",name="Full game",exact=True).tap()
            card.get_by_text("Live market",exact=True).wait_for()
            self.assertEqual(errors,[])
            browser.close()

    def test_mobile_disclosures_polling_and_fallback(self):
        now=datetime.now(timezone.utc)
        start=iso(now+timedelta(hours=2))
        games=[dict(sport="NBA",id=str(i),away=f"Away {i}",home=f"Home {i}",
                    start_utc=start,state="pre") for i in range(1,61)]
        games.extend(dict(sport=s,id=str(i),away=f"Away {i}",home=f"Home {i}",start_utc=start,state="pre")
                     for i,s in enumerate(("NHL","NFL","NCAAB","NCAAF"),61))
        history=[dict(sport=g["sport"],event_id=g["id"],date=start,away=g["away"],home=g["home"],
                      away_stats={"games":18,"avg_scored":102}, home_stats={"games":20,"avg_scored":110})
                 for g in games]
        # Large nested fixture, representative of player box scores, not real games/odds.
        athletes=[{"name":f"Fixture athlete {i}","statistics":{"points":i,"rebounds":i%7,
                   "splits":{"home":{"average":9},"away":{"average":11}}}} for i in range(40)]
        expanded=[dict(sport=g["sport"],id=g["id"],start=start,matchup=g["away"]+" @ "+g["home"],
                       venue="Fixture Arena",teams={"home":{"name":g["home"],"statistics":{"status":"CONNECTED","games_played":20}},
                       "away":{"name":g["away"],"statistics":{"status":"CONNECTED","games_played":18}}},
                       event_details={"player_statistics":athletes},player_props_status="API_KEY_REQUIRED",player_props=[])
                  for g in games]
        # Simulate stale college offers and valid pro offers from a previously published feed.
        for g in expanded:
            if g["sport"] in ("NHL","NFL","NCAAB","NCAAF") or g["id"]=="1":
                g["player_props"]=[{"player":g["sport"]+" Fixture","market":"player_points","side":side,"line":1.5,"bookmaker":"fixture_book","decimal_odds":1.91} for side in ("Over","Under")]
                g["player_props_status"]="CONNECTED"
        expanded[0]["player_history_research"]={"generated_utc":iso(now),"rows":[
            {"player":"Research Fixture","athlete_id":"r1","market":"player_points","projected_stat":22.5,
             "baseline_stat":21,"sample_games":6,"historical_exposure":31.5,"exposure_type":"minutes",
             "rate_per_exposure":.71,"method":"EXPOSURE_SHRINKAGE","participation":"CURRENT_ROSTER_AND_PLAYING_TIME_UNVERIFIED"}]}
        # Old feed carries a moneyline/spread; only combined total survives the dashboard filter.
        expanded[0]["sportsbook_odds"]=[{"overUnder":221.5,"details":"Fixture spread -7","homeTeamOdds":{"moneyLine":-150}}]
        totals=[dict(sport=g["sport"],event_id=g["id"],start_utc=start,home=g["home"],away=g["away"],
                     market=market,segment=label,projected_total=projection,line=line,selection=selection,status="RESEARCH_LEAN",
                     prediction_utc=iso(now),model_version="fixture_totals")
                for g in [games[0],*games[-4:]]
                for market,label,projection,line,selection in ([("totals","Full game",6,5.5,"OVER"),("totals_p1","First period",2,1.5,"OVER")] if g["sport"]=="NHL"
                    else [("totals","Full game",150,145.5,"OVER"),("totals_h1","First half",75,70.5,"OVER"),("totals_h2","Second half (regulation)",75,None,None)])]
        # A missing line, a pass, or mismatch must never be shown as a valid lean.
        totals.extend([
            dict(totals[0],event_id="2",home=games[1]["home"],away=games[1]["away"],line=None,selection=None,status="LINE_UNAVAILABLE"),
            dict(totals[0],event_id="3",home=games[2]["home"],away=games[2]["away"],projected_total=145.6,selection="PASS",status="PASS_SMALL_DIFFERENCE"),
            dict(totals[0],event_id="4",home="Different team",away=games[3]["away"]),
            dict(totals[0],event_id="5",home=games[4]["home"],away=games[4]["away"],start_utc=iso(now+timedelta(hours=3))),
            dict(totals[0],event_id="6",home=games[5]["home"],away=games[5]["away"],prediction_utc=start),
            dict(totals[0],event_id="7",home=games[6]["home"],away=games[6]["away"],projected_total=141,selection="UNDER"),
            dict(totals[0],event_id="8",home=games[7]["home"],away=games[7]["away"],projected_total=None,selection=None,status="INSUFFICIENT_HISTORY"),
        ])
        totals.append(dict(sport="NBA",event_id="legacy",start_utc=start,predicted_winner="STALE WINNER",confidence=.9))
        snapshot=dict(health={"connected":5,"total_feeds":5,"updated_utc":iso(now)},
                      total_games=len(games),upcoming_games=games,live_games=[],completed_games=[])
        outcomes=[dict(sport=g["sport"],event_id=g["id"],start_utc=start,home=g["home"],away=g["away"],
                       prediction_utc=iso(now),model_version="fixture",model_sha256="fixture-hash",model="RF",
                       raw_home_probability=.65,raw_away_probability=.35,predicted_winner=g["home"],
                       status="RESEARCH_FORECAST",home_sample=12,away_sample=10,home_win_pct=.6,away_win_pct=.4,
                       home_avg_margin=4,away_avg_margin=-2,bankroll="PRIVATE_SENTINEL")
                  for g in games[:-1]]
        outcomes[1].update(status="UNAVAILABLE", reason="INSUFFICIENT_TEAM_HISTORY", predicted_winner=None,
                           raw_home_probability=None, raw_away_probability=None)
        outcomes[2]["home"]="Incorrect fixture team"
        outcome_data=dict(scope="TEAM_OUTCOME_RESEARCH",calibrated=False,generated_utc=iso(now),
                          predictions=outcomes,results=[dict(outcomes[0],start_utc=iso(now-timedelta(hours=3)),prediction_utc=iso(now-timedelta(hours=5)),result="CORRECT",actual_winner=outcomes[0]["home"],
                          final_home_score=110,final_away_score=101)],
                          performance={"overall":{"graded_count":1,"correct":1,"incorrect":0,"pending":0,"ties":0,"accuracy":1.0,"brier":.1225},
                                       "by_sport":{}},secret="PRIVATE_SENTINEL")
        outcome_data["locked_results"]=[dict(outcome_data["results"][0],locked=True,
            predicted_winner=outcomes[0]["away"],raw_home_probability=.48,
            raw_away_probability=.52,result="INCORRECT",brier=.2704)]
        outcome_data["intelligence"]={"generated_utc":iso(now),"predictions":[dict(
            sport=games[0]["sport"],event_id=games[0]["id"],home=games[0]["home"],away=games[0]["away"],
            start_utc=start,research_winner=games[0]["home"],confidence_tier="PASS",confidence_reason="Unverified lineups",
            model_rows=[{"model":"ELO_SHRUNK","raw_home_probability":.61,"empirical_home_probability":None}],
            direction_agreement=True,model_spread=.08,validation={"status":"PARTIAL","unverified":["confirmed_lineups"],
            "schedule_verified":True,"injury_report_groups":1,"source_utc":iso(now),"venue":"Fixture Arena",
            "reported_injuries":[{"player":"Fixture Player","reported_status":"Questionable"}],
            "schedule_rest":{"away":{"projected_gap_hours":24,"intervening_scheduled_games":1},
                             "home":{"projected_gap_hours":48,"intervening_scheduled_games":0}}})],
            "performance":{"NBA/ELO_SHRUNK":{"graded":1,"correct":1,"incorrect":0,"brier":.1521}}}
        calls={"engine":0,"expanded":0}
        with sync_playwright() as p:
            executable=os.environ.get("CHROMIUM_EXECUTABLE")
            browser=p.chromium.launch(executable_path=executable,headless=True,args=["--no-sandbox"])
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[]
            page.on("pageerror",lambda error: errors.append(str(error)))
            def route(r):
                path=r.request.url
                if path==ORIGIN+"/": r.fulfill(status=200,content_type="text/html",body=HTML.read_text())
                elif "/api/dashboard" in path:
                    calls["engine"]+=1
                    snapshot["health"]["updated_utc"]=iso(datetime.now(timezone.utc))
                    # Force actual reconciliation instead of unchanged-snapshot fast path.
                    snapshot["upcoming_games"][0]["state"]="pre-"+str(calls["engine"])
                    r.fulfill(json=snapshot,headers={"Access-Control-Allow-Origin":"*"})
                elif path.endswith("/sports.json"): 
                    calls["expanded"]+=1
                    r.fulfill(json={"updated_utc":iso(now),"games":expanded,"player_history_health":{"status":"RESEARCH_ONLY","history_by_sport":{"NBA":{"events":5}}}})
                elif path.endswith("/expanded_stats.json"): r.fulfill(json={"generated_utc":iso(now),"games":history})
                elif path.endswith("/daily_reports.json"): r.fulfill(json={"scope":"DAILY_PREDICTION_RESEARCH","date":"2026-12-17","mode":"TRACK_ONLY","calibrated":False,"reports":[
                    {"slot":"12:00","status":"RECORDED","captured_utc":iso(now),"delay_minutes":5,"sources":{},"games":[dict(outcomes[0],research_winner="Home 1",challenger_winner="Away 1",winner_changed=False,totals=[],player_research=[])]},
                    {"slot":"14:00","status":"PENDING","games":[]},{"slot":"17:00","status":"PENDING","games":[]}]})
                elif path.endswith("/torch_predictions.json"): r.fulfill(json={"scope":"TORCH_PROSPECTIVE_RESEARCH","mode":"TRACK_ONLY","generated_utc":iso(now),"predictions":[{"sport":"NBA","event_id":"1","start_utc":start,"prediction_utc":iso(now),"status":"PENDING","probabilities":{"TORCH_MLP":.62,"TORCH_REGULARIZED":.42,"ADAPTIVE_TORCH_REG_20":.56}}],"performance":{"NBA":{"graded":1,"pending":1,"metrics":{"TORCH_MLP":{"accuracy":1.0,"brier":.1444},"TORCH_REGULARIZED":{"accuracy":0.0,"brier":.3364}}}}})
                elif path.endswith("/outcome_predictions.json"): r.fulfill(json=outcome_data)
                elif path.endswith("/model_predictions.json"): r.fulfill(json={"generated_utc":iso(now),"market_scope":"GAME_TOTALS_ONLY","predictions":totals,"total_results":[dict(sport="NBA",event_id="graded-1",model_version="fixture_totals",home="Final Home",away="Final Away",start_utc=iso(now-timedelta(hours=10)),prediction_utc=iso(now-timedelta(hours=12)),projected_total=150,actual_total=160,absolute_error=10,final=True,selection="OVER",line=145.5,line_prediction_utc=iso(now-timedelta(hours=12)),line_projected_total=150,ou_result="WIN")]})
                else: r.fulfill(status=404)
            page.route("**/*",route)
            page.goto(ORIGIN+"/")
            page.locator("#upcoming .match-card").first.wait_for()
            self.assertTrue(page.locator("#upcoming .quote").first.is_visible())
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            self.assertEqual(page.locator("#heroGames").inner_text(),str(len(games)))
            self.assertEqual(page.locator("#heroLive").inner_text(),"0")
            self.assertEqual(page.locator("#heroFeeds").inner_text(),"5/5")
            self.assertEqual(page.locator("#heroStatus").get_attribute("data-state"),"online")
            dock=page.locator("#bottomDock")
            self.assertTrue(dock.is_visible())
            self.assertEqual(dock.get_by_role("button",name="Home").get_attribute("aria-pressed"),"true")
            dock.get_by_role("button",name="Live",exact=True).tap()
            self.assertFalse(page.locator("#deskHero").is_visible())
            self.assertEqual(dock.get_by_role("button",name="Live",exact=True).get_attribute("aria-pressed"),"true")
            dock.get_by_role("button",name="More",exact=True).tap()
            self.assertEqual(dock.get_by_role("button",name="More",exact=True).get_attribute("aria-expanded"),"true")
            self.assertTrue(page.locator("#viewShelf").evaluate("(e)=>e.classList.contains('show-all')"))
            dock.get_by_role("button",name="Home",exact=True).tap()
            self.assertTrue(page.locator("#deskHero").is_visible())
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            page.locator("#viewNav").get_by_role("button",name="Trending",exact=True).tap()
            game=page.locator("#soon > details").first
            game.wait_for()
            page.wait_for_function("document.querySelector('#expandedStatus').textContent.includes('expanded:')")
            self.assertEqual(game.locator("details").count(),0,"Closed cards must not materialize nested fields")
            page.locator("#viewNav").get_by_role("button",name="Predictions",exact=True).tap()
            page.locator("#outcomes > article").first.wait_for()
            page.wait_for_function("document.querySelector('#outcomeStatus').textContent.includes('61 research forecasts')")
            self.assertEqual(page.locator("#outcomes > article").count(),len(games))
            self.assertIn("Insufficient team history",page.locator("#outcomes").inner_text())
            self.assertIn("Schedule changed",page.locator("#outcomes").inner_text())
            self.assertIn("No published forecast",page.locator("#outcomes").inner_text())
            self.assertIn("Raw research probability: 65.0%",page.locator("#outcomes").inner_text())
            self.assertNotIn("STALE WINNER",page.locator("#outcomes").inner_text())
            self.assertFalse(page.locator("#predictions").is_visible())
            cards=page.locator("#outcomes > article > details")
            self.assertIn("Full-game O/U: OVER 145.5",cards.nth(0).inner_text())
            self.assertIn("Projected: 150 points",cards.nth(0).inner_text())
            self.assertIn("Full-game O/U: N/A",cards.nth(1).inner_text())
            self.assertIn("Full-game O/U: PASS",cards.nth(2).inner_text())
            for i in (3,4,5,7):
                self.assertIn("Full-game O/U: N/A",cards.nth(i).inner_text())
            self.assertIn("Full-game O/U: UNDER 145.5",cards.nth(6).inner_text())
            for league in ("NFL","NCAAB","NCAAF"):
                self.assertIn("Full-game O/U: OVER 145.5",cards.filter(has=page.locator(".sport-label",has_text=re.compile("^"+league+"$"))).first.inner_text())
            self.assertIn("Full-game O/U: OVER 5.5",cards.filter(has=page.locator(".sport-label",has_text=re.compile("^NHL$"))).first.inner_text())
            self.assertIn("Projected: 6 goals",cards.filter(has=page.locator(".sport-label",has_text=re.compile("^NHL$"))).first.inner_text())
            self.assertEqual(cards.locator(".outcome-total").count(),len(games))
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            forecast=cards.first
            forecast.locator(":scope > summary").tap()
            self.assertTrue(forecast.get_by_text("Historical factor",exact=True).is_visible())
            self.assertTrue(forecast.get_by_text("Original Torch: Home 1 · 62.0%",exact=True).is_visible())
            self.assertTrue(forecast.get_by_text("Regularized Torch: Away 1 · 58.0%",exact=True).is_visible())
            self.assertTrue(forecast.get_by_text("Totals model: fixture_totals",exact=False).is_visible())
            self.assertTrue(forecast.get_by_text("Independent challengers",exact=False).is_visible())
            self.assertTrue(forecast.get_by_text("ELO_SHRUNK: 61.0% home",exact=False).is_visible())
            self.assertTrue(forecast.get_by_text("Grade PASS",exact=False).is_visible())
            self.assertTrue(forecast.get_by_text("Schedule identity: Verified",exact=False).is_visible())
            self.assertTrue(forecast.get_by_text("Fixture Player · Reported status: Questionable",exact=True).is_visible())
            self.assertTrue(forecast.get_by_text("Start-to-start gap:",exact=False).is_visible())
            handle=forecast.element_handle()
            page.wait_for_timeout(4500)
            self.assertTrue(forecast.evaluate("(e)=>e.open"))
            self.assertTrue(handle.evaluate("(e)=>e===document.querySelector('#outcomes > article > details')"))
            self.assertNotIn("PRIVATE_SENTINEL",page.locator("body").inner_text())
            page.locator("#nav").get_by_role("button",name="NFL",exact=True).tap()
            page.wait_for_function("document.querySelectorAll('#outcomes > article').length===1")
            page.locator("#nav").get_by_role("button",name="ALL",exact=True).tap()
            page.wait_for_function("document.querySelectorAll('#outcomes > article').length===64")
            page.locator("#viewNav").get_by_role("button",name="Daily Report",exact=True).tap()
            daily=page.locator("#dailyReports")
            daily.get_by_text("12:00 PM",exact=True).tap()
            daily.get_by_text("Research winner: Home 1",exact=True).wait_for()
            self.assertTrue(daily.get_by_text("2:00 PM",exact=True).is_visible())
            self.assertTrue(daily.get_by_text("5:00 PM",exact=True).is_visible())
            self.assertEqual(page.evaluate("resultDate('2026-12-18')"),"2026-12-18")
            self.assertEqual(page.evaluate("resultDate('2026-12-18T02:00:00Z')"),"2026-12-17")
            daily.get_by_text("12:00 PM",exact=True).tap()
            page.locator("#viewNav").get_by_role("button",name="Results",exact=True).tap()
            page.locator("#resultsDateNav").get_by_role("button",name="Last 3 Days").tap()
            page.locator("#outcomeResults").get_by_text("Locked · Away 1 · INCORRECT",exact=True).wait_for()
            self.assertIn("Torch prospective results",page.locator("#outcomeMetrics").inner_text())
            self.assertIn("Original · Home 1 · CORRECT",page.locator("#outcomeResults").inner_text())
            self.assertIn("Locked accuracy 0/1",page.locator("#outcomeMetrics").inner_text())
            self.assertIn("Original accuracy 1/1",page.locator("#outcomeMetrics").inner_text())
            page.locator("#modelPerformance").get_by_text("Predicted 150 · Actual 160 points",exact=True).wait_for()
            self.assertTrue(page.locator("#modelPerformance").get_by_text("OVER 145.5 · WIN",exact=True).is_visible())
            self.assertIn("Brier score",page.locator("#outcomeMetrics").inner_text())
            self.assertIn("NBA/ELO_SHRUNK",page.locator("#outcomeMetrics").inner_text())
            self.assertNotIn("PRIVATE_SENTINEL",page.locator("body").inner_text())
            page.locator("#viewNav").get_by_role("button",name="Parlays",exact=True).tap()
            self.assertTrue(page.locator("#researchNotes").is_visible())
            page.locator("#researchNotes").fill("Research fixture")
            page.wait_for_timeout(2500)
            self.assertEqual(page.locator("#researchNotes").input_value(),"Research fixture")
            page.locator("#viewNav").get_by_role("button",name="Markets",exact=True).tap()
            prediction=page.locator("#predictions > article > details").first
            prediction.wait_for()
            self.assertNotIn("STALE WINNER",page.locator("#predictions").inner_text())
            prediction.locator(":scope > summary").tap()
            self.assertTrue(prediction.get_by_text("First half · OVER 70.5",exact=True).is_visible())
            self.assertTrue(prediction.get_by_text("Second half (regulation) · Projection 75",exact=True).is_visible())
            prediction.locator(":scope > summary").tap()
            page.locator("#viewNav").get_by_role("button",name="Trending",exact=True).tap()
            game.wait_for()
            node_count=page.locator("*").count()
            # Each outcome has exactly three lightweight totals summary nodes.
            # Keep the original nested-player DOM budget after accounting for them.
            totals_nodes=page.locator(".outcome-total, .outcome-total *").count()
            self.assertLessEqual(totals_nodes,3*len(games))
            daily_nodes=page.locator("#dailyReports, #dailyReports *").count()
            self.assertLessEqual(daily_nodes,40,"Three collapsed report slots must remain lightweight")
            # The Daylight navigation/hero is fixed-size chrome, not per-game or player data.
            # Preserve the existing data-DOM budget, allowing only its explicitly bounded replacement shell.
            shell_nodes=page.locator("#deskHero, #deskHero *, #viewShelf, #viewShelf *, #bottomDock, #bottomDock *, #viewHeading, #viewHeading *, .header-actions, .header-actions *").count()
            self.assertLessEqual(shell_nodes,85,"Navigation and hero must remain compact")
            self.assertLess(node_count-totals_nodes-daily_nodes-(shell_nodes-12),3300,"Large fixture must not eagerly build nested player DOM")
            game.locator(":scope > summary").tap()
            overview=game.locator("details").filter(has=page.locator("summary",has_text="Game overview")).first
            overview.locator(":scope > summary").tap()
            self.assertTrue(game.evaluate("(e)=>e.open"))
            self.assertTrue(overview.evaluate("(e)=>e.open"))
            handle=game.element_handle()
            prior=calls["engine"]
            page.wait_for_function("document.querySelector('#soon details[open]')?.textContent.includes('pre-')") 
            page.wait_for_timeout(4500) # Multiple real two-second polling ticks.
            self.assertGreater(calls["engine"],prior)
            self.assertTrue(game.evaluate("(e)=>e.open"))
            self.assertTrue(overview.evaluate("(e)=>e.open"))
            self.assertTrue(handle.evaluate("(e)=>e===document.querySelector('#soon > details')"))
            player=game.locator("details").filter(has=page.locator("summary",has_text="Player statistics")).first
            player.locator(":scope > summary").tap()
            self.assertTrue(player.evaluate("(e)=>e.open"))
            self.assertIn("Fixture athlete",player.inner_text())
            player.locator(":scope > summary").tap()
            page.wait_for_function("Array.from(document.querySelectorAll('#soon details')).some(d=>d.querySelector('summary')?.textContent.startsWith('Player statistics — ')&&!d.open&&d.childElementCount===1)")
            self.assertEqual(player.locator("details").count(),0)
            game.locator(":scope > summary").tap()
            page.wait_for_function("!document.querySelector('#soon > details').open&&document.querySelector('#soon > details').childElementCount===1")
            game.locator(":scope > summary").tap()
            self.assertTrue(game.evaluate("(e)=>e.open"))
            self.assertTrue(game.get_by_text(re.compile(r"^Game overview — ")).is_visible())
            market=game.get_by_text("Sportsbook totals",exact=True)
            market.tap()
            self.assertNotIn("Fixture spread",game.inner_text())
            self.assertNotIn("moneyLine",game.inner_text())
            page.locator("#viewNav").get_by_role("button",name="Player Props",exact=True).tap()
            hot=page.locator("#hotProps")
            hot.locator(".prop-row").first.wait_for()
            self.assertIn("NHL Fixture",hot.inner_text())
            self.assertIn("NFL Fixture",hot.inner_text())
            self.assertNotIn("NCAAB Fixture",hot.inner_text())
            self.assertNotIn("NCAAF Fixture",hot.inner_text())
            self.assertIn("NBA Fixture",hot.inner_text())
            awaiting=hot.locator("details[data-panel-key^='prop-awaiting/']").first
            awaiting.wait_for(state="visible",timeout=10000)
            self.assertIn("N/A · 59 matchups awaiting player lines",awaiting.inner_text())
            awaiting.locator(":scope > summary").tap()
            awaiting.get_by_text("NBA · Away 2 @ Home 2",exact=True).wait_for()
            self.assertIn("NBA · Away 2 @ Home 2",awaiting.inner_text())
            self.assertIn("N/A · Source connection pending",awaiting.inner_text())
            awaiting.locator(":scope > summary").tap()
            research=hot.locator("details[data-panel-key^='player-research/']").first
            research.locator(":scope > summary").tap()
            self.assertTrue(research.get_by_text("Research Fixture · Points · Projection 22.5",exact=True).is_visible())
            self.assertTrue(research.get_by_text("Historical team association only.",exact=False).is_visible())
            research.locator(":scope > summary").tap()
            row=hot.locator(".prop-row").first
            self.assertEqual(row.locator(".qprice").all_text_contents(),["-110","-110"])
            row.locator(":scope > summary").tap()
            page.wait_for_timeout(2500)
            self.assertTrue(row.evaluate("(e)=>e.open"))
            page.locator("#marketNav").get_by_role("button",name="Points",exact=True).tap()
            page.wait_for_timeout(1500)
            self.assertIn("NBA Fixture",hot.inner_text())
            self.assertTrue(page.locator("#marketNav").get_by_role("button",name="Steals",exact=True).is_visible())
            self.assertTrue(page.locator("#marketNav").get_by_role("button",name="Completions",exact=True).is_visible())
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
            # College sport selection retains team games and box scores, but hides betting props.
            for league in ("NCAAB","NCAAF"):
                page.locator("#nav").get_by_role("button",name=league,exact=True).tap()
                page.wait_for_function("document.querySelector('#hotProps').textContent.includes('only')")
                page.locator("#viewNav").get_by_role("button",name="Trending",exact=True).tap()
                college=page.locator("#soon > details").filter(has=page.locator("summary",has_text=league+" ·")).first
                college.wait_for()
                college.locator(":scope > summary").tap()
                self.assertTrue(college.get_by_text(re.compile(r"^Player statistics — ")).is_visible())
                self.assertEqual(college.get_by_text("Player props",exact=True).count(),0)
                self.assertEqual(college.get_by_text("Player props status",exact=True).count(),0)
                page.locator("#viewNav").get_by_role("button",name="Teams",exact=True).tap()
                expanded_card=page.locator("#expanded > article > details").filter(has=page.locator("summary",has_text=league+" ·")).first
                expanded_card.locator(":scope > summary").tap()
                self.assertEqual(expanded_card.get_by_text("Player props",exact=True).count(),0)
                page.locator("#viewNav").get_by_role("button",name="Player Props",exact=True).tap()
            page.locator("#nav").get_by_role("button",name="NBA",exact=True).tap()
            page.wait_for_function("document.querySelector('#hotProps').textContent.includes('NBA Fixture')")
            # Check historical-only data still appears if the detailed feed is unavailable.
            fallback=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            fallback.route("**/*",route)
            fallback.route("**/sports.json",lambda r:r.fulfill(status=503))
            fallback.goto(ORIGIN+"/")
            fallback.locator("#viewNav").get_by_role("button",name="Teams",exact=True).tap()
            fallback.locator("#expanded > article").first.wait_for(state="attached")
            self.assertEqual(fallback.locator("#expanded > article").count(),len(history))
            section=fallback.locator("main > details").filter(has=fallback.get_by_text("Expanded Team Data & Markets",exact=True))
            if not section.evaluate("(e)=>e.open"): section.locator(":scope > summary").tap()
            fallback.locator("#expanded > article > details > summary").first.tap()
            self.assertTrue(fallback.get_by_text("Historical team statistics",exact=False).first.is_visible())
            self.assertEqual(errors,[])
            print(f"Closed dashboard DOM: {node_count} elements; engine polls: {calls['engine']}; historical fallback: {len(history)} games.")
            browser.close()
if __name__ == "__main__":
    unittest.main()





