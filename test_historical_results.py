import unittest
import tempfile
from pathlib import Path
from datetime import datetime, timezone
from historical_results import publish_history

class HistoricalResultsTests(unittest.TestCase):
    def test_persistence_and_pregame_only(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            now=datetime(2026,12,18,16,tzinfo=timezone.utc)
            final=dict(sport="NBA",event_id="1",date="2026-12-18T02:00:00Z",home="A",away="B",home_score=100,away_score=90,totals_h1=95)
            p=dict(sport="NBA",event_id="1",start_utc=final["date"],prediction_utc="2026-12-17T20:00:00Z",home="A",away="B",market="totals_h1",projected_total=96,line=94,selection="OVER",status="RESEARCH_LEAN",model_version="v1")
            invalid=dict(p,event_id="2",prediction_utc="2026-12-18T03:00:00Z")
            data=publish_history([final],[p,invalid],now,root)
            self.assertEqual(len(data["games"]),1)
            self.assertEqual(len(data["segments"]),1)
            self.assertEqual(data["segments"][0]["result"],"WIN")
            self.assertEqual(publish_history([],[],now,root),data)
    def test_push_and_missing_segment(self):
        with tempfile.TemporaryDirectory() as d:
            now=datetime(2026,12,18,16,tzinfo=timezone.utc)
            g=dict(sport="NFL",event_id="1",date="2026-12-17T20:00:00Z",home="A",away="B",home_score=20,away_score=10)
            p=dict(sport="NFL",event_id="1",start_utc=g["date"],prediction_utc="2026-12-17T10:00:00Z",home="A",away="B",market="totals_h1",projected_total=14,line=13,selection="OVER",status="RESEARCH_LEAN",model_version="v1")
            data=publish_history([g],[p],now,Path(d))
            self.assertEqual(data["segments"][0]["result"],"UNAVAILABLE")
            g["totals_h1"]=13
            self.assertEqual(publish_history([g],[],now,Path(d))["segments"][0]["result"],"PUSH")
