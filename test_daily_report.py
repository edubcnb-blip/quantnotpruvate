import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock
from daily_report import publish, ET
from verification_policy import verification_limit
from odds_quota import QuotaSession
from free_sources import check

def ts(hour,minute=0,day=17,month=12):
    return datetime(2026,month,day,hour,minute,tzinfo=ET).astimezone(timezone.utc)

def write(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(payload))

def fixtures(root,now,winner="Home",stale=False):
    start=ts(20)
    generated=(now-timedelta(hours=1) if stale else now-timedelta(minutes=2)).isoformat()
    match={"sport":"NBA","event_id":"1","home":"Home","away":"Away","start_utc":start.isoformat(),"prediction_utc":generated}
    outcome=dict(match,status="RESEARCH_FORECAST",predicted_winner=winner,raw_home_probability=.65 if winner=="Home" else .35)
    early=dict(outcome,event_id="2",start_utc=ts(11).isoformat())
    other_day=dict(outcome,event_id="3",start_utc=ts(20,day=18).isoformat())
    challenger=dict(match,research_winner="Away",direction_agreement=False,model_spread=.3,validation={"status":"SCHEDULE_ONLY"})
    total=dict(match,market="totals",segment="Full game",projected_total=220,line=225,selection="UNDER",line_source="ESPN scoreboard")
    player={"sport":"NBA","id":"1","start":start.isoformat(),"teams":{"home":{"name":"Home"},"away":{"name":"Away"}},
            "player_history_research":{"generated_utc":generated,"rows":[{"player":"Fixture","market":"player_points","projected_stat":22}]},"player_props":[]}
    write(root/"public/outcome_predictions.json",{"scope":"TEAM_OUTCOME_RESEARCH","generated_utc":generated,
          "predictions":[outcome,early,other_day],"intelligence":{"generated_utc":generated,"predictions":[challenger]}})
    write(root/"public/model_predictions.json",{"generated_utc":generated,"predictions":[total,dict(total,home="Wrong",line=999)]})
    write(root/"public/sports.json",{"updated_utc":generated,"games":[player]})

class DailyReportTests(unittest.TestCase):
    def test_three_slots_fresh_identity_immutable_and_changes(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            self.assertEqual([r["status"] for r in publish(root,ts(11))["reports"]],["PENDING"]*3)
            fixtures(root,ts(12,5))
            noon=publish(root,ts(12,5))["reports"][0]
            self.assertEqual(noon["status"],"RECORDED")
            self.assertEqual(noon["eligible_games"],1)
            self.assertEqual(noon["games"][0]["totals"][0]["line"],225)
            self.assertEqual(len(noon["games"][0]["totals"]),1)
            self.assertEqual(noon["games"][0]["player_research_count"],1)
            fixtures(root,ts(12,20),"Away")
            self.assertEqual(publish(root,ts(12,20))["reports"][0],noon)
            fixtures(root,ts(14,5),"Away")
            two=publish(root,ts(14,5))["reports"][1]
            self.assertEqual(two["winner_changes"],1)
            self.assertEqual(two["games"][0]["previous_winner"],"Home")
            fixtures(root,ts(17,10),"Away")
            five=publish(root,ts(17,10))["reports"][2]
            self.assertEqual(five["status"],"RECORDED")
            self.assertEqual(five["winner_changes"],0)
            self.assertEqual(len(json.loads((root/"research_state/daily_reports/2026-12-17.json").read_text())["reports"]),3)
            self.assertEqual([r["status"] for r in publish(root,ts(0,day=18))["reports"]],["PENDING"]*3)
    def test_missing_or_stale_slot_not_backfilled(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            fixtures(root,ts(12,5),stale=True)
            self.assertEqual(publish(root,ts(12,5))["reports"][0]["status"],"AWAITING_SOURCE")
            fixtures(root,ts(14,5))
            self.assertEqual(publish(root,ts(14,5))["reports"][0]["status"],"MISSED")
    def test_missed_day_persisted_through_rollover(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            publish(root,ts(23,59))
            archive=root/"research_state/daily_reports/2026-12-17.json"
            prior=json.loads(archive.read_text())
            self.assertEqual([r["status"] for r in prior["reports"]],["MISSED"]*3)
            publish(root,ts(0,day=18))
            self.assertEqual(json.loads(archive.read_text()),prior)

    def test_rollover_finalizes_unobserved_slots_without_backdating(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path);fixtures(root,ts(12,5))
            publish(root,ts(12,5))
            archive=root/"research_state/daily_reports/2026-12-17.json"
            publish(root,ts(0,day=18))
            rows=json.loads(archive.read_text())["reports"]
            self.assertEqual([r["status"] for r in rows],["RECORDED","MISSED","MISSED"])
            self.assertEqual(rows[1]["missed_observed_utc"],ts(0,day=18).isoformat())
            self.assertEqual(rows[1]["games"],[])
    def test_dst_and_quota_windows(self):
        self.assertEqual(ts(12).hour,17)
        self.assertEqual(ts(12,month=7).hour,16)
        self.assertEqual([verification_limit(ts(h),"props") for h in (0,11,12,13,14,17,18)],[0,2,2,2,4,6,6])
        self.assertEqual([verification_limit(ts(h),"totals") for h in (0,12,14,17)],[0,2,5,8])
        with tempfile.TemporaryDirectory() as root:
            session=Mock()
            guard=QuotaSession(session,"props",root=root,now=ts(10),final_verification=True)
            self.assertEqual(guard.get("https://example.test/events").status_code,460)
            session.get.assert_not_called()
            guard=QuotaSession(session,"props",root=root,now=ts(12),final_verification=True)
            response=Mock(ok=True,headers={"x-requests-remaining":"100","x-requests-last":"1"})
            response.json.return_value={"bookmakers":[{"key":"fixture"}]}
            session.get.return_value=response
            url="https://example.test/events/1/odds"
            self.assertTrue(guard.get(url,params={"markets":"a","regions":"us"}).ok)
            self.assertEqual(guard.get(url,params={"markets":"a,b","regions":"us"}).status_code,460)
            guard=QuotaSession(session,"props",root=root,now=ts(13),final_verification=True)
            self.assertTrue(guard.get(url,params={"markets":"a","regions":"us"}).ok)
            self.assertEqual(session.get.call_count,1)
    def test_free_nhl_source_matches_identity_and_nba_index_not_lineup(self):
        now=ts(12)
        r=Mock()
        r.json.return_value={"currentDate":"2026-12-17","games":[{"id":"official","startTimeUTC":ts(20).isoformat(),"homeTeam":{"abbrev":"LAK"},"awayTeam":{"abbrev":"NYR"}}]}
        nba=Mock(text="Official Injury Report")
        session=Mock()
        session.get.side_effect=[r,nba]
        g={"sport":"NHL","start":ts(20).isoformat(),"teams":{"home":{"abbreviation":"LA"},"away":{"abbreviation":"NYR"}}}
        out={"games":[g],"feeds":{"NHL":{"status":"CONNECTED"}}}
        result=check(out,session,now)
        self.assertEqual(result["NHL_OFFICIAL_SCORE"]["matched"],1)
        self.assertEqual(g["independent_schedule_check"]["status"],"MATCHED")
        self.assertEqual(result["NBA_OFFICIAL_INJURY_INDEX"]["status"],"INDEX_REACHABLE_PDF_NOT_PARSED")
        session.reset_mock()
        check(out,session,ts(10))
        session.get.assert_not_called()

if __name__=="__main__": unittest.main()
