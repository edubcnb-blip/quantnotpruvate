import unittest
import pandas as pd
from torch_publish import public_snapshot
from torch_prospective import MODELS, VERSION


class PublishTest(unittest.TestCase):
    def test_allowlist(self):
        now=pd.Timestamp("2026-12-19T03:00Z")
        row=dict(version=VERSION,sport="NBA",event_id="1",home_id="H",away_id="A",start_utc=(now+pd.Timedelta(hours=4)).isoformat(),
                 prediction_utc=now.isoformat(),status="PENDING",probabilities=dict.fromkeys(MODELS,.6),
                 bankroll=150,training_games=100,regularized_audit={"internal":True})
        result=public_snapshot([row],now)
        self.assertEqual(len(result["predictions"]),1)
        self.assertEqual(set(result["predictions"][0]),{"sport","event_id","start_utc","prediction_utc","status","probabilities","home_id","away_id"})
        self.assertNotIn("bankroll",str(result))
        row["prediction_utc"]=row["start_utc"]
        self.assertEqual(public_snapshot([row],now)["predictions"],[])
