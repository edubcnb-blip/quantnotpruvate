import json
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from health_gate import check, LEAGUES

class HealthGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.now = datetime(2026,12,12,tzinfo=timezone.utc)
        self.sports = dict(mode="TRACK_ONLY", updated_utc=self.now.isoformat(), feeds={l:dict(status="CONNECTED",games=0) for l in LEAGUES},games=[])
        self.pred = dict(mode="TRACK_ONLY",generated_utc=self.now.isoformat(),prediction_count=0,predictions=[])
    def run_check(self):
        for name, data in [("sports.json",self.sports),("model_predictions.json",self.pred)]:
            (self.root/name).write_text(json.dumps(data))
        return check(self.root,self.now)
    def test_healthy(self):
        self.assertEqual(self.run_check(),[])
    def test_stale(self):
        self.sports["updated_utc"]=(self.now-timedelta(hours=2)).isoformat()
        self.assertTrue(any("freshness" in e for e in self.run_check()))
    def test_disconnected(self):
        self.sports["feeds"]["NBA"]["status"]="ERROR"
        self.assertTrue(any("NBA" in e for e in self.run_check()))
    def test_count(self):
        self.pred["prediction_count"]=1
        self.assertTrue(any("count" in e for e in self.run_check()))
    def test_late_duplicate(self):
        row=dict(sport="NBA",event_id="1",home_probability=0.6,prediction_utc=self.now.isoformat(),start_utc=self.now.isoformat())
        self.pred.update(predictions=[row,row],prediction_count=2)
        errors=self.run_check()
        self.assertTrue(any("Late" in e for e in errors))
        self.assertTrue(any("duplicate" in e for e in errors))
