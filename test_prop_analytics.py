import unittest
from prop_analytics import analyze

class PropTests(unittest.TestCase):
    def test_history(self):
        rows=[dict(event_id=str(i),date=f"2026-11-{i:02d}T00:00:00Z",completed=True,minutes=30,points=i,rebounds=5,assists=3,opponent_id="A",venue="home") for i in range(1,21)]
        rows += [rows[-1],dict(rows[-1],event_id="future",date="2026-12-02T00:00:00Z",points=100)]
        result=analyze(dict(market="player_points",line=18,side="Over"),rows,"2026-12-01T00:00:00Z","A")
        self.assertEqual(result["last_5"]["average"],18)
        self.assertEqual(result["last_5"]["hits"],2)
        self.assertEqual(result["last_5"]["pushes"],1)
        self.assertEqual(result["last_5"]["historical_hit_rate"],.5)
        self.assertEqual(result["last_20"]["games"],20)
        self.assertEqual(result["opponent_history"]["games"],20)
        self.assertIsNone(result["model_probability"])

    def test_empty(self):
        result=analyze(dict(market="player_points",line=20.5,side="Under"),[],"2026-12-01T00:00:00Z")
        self.assertEqual(result["status"],"INSUFFICIENT_HISTORY")
        self.assertIsNone(result["last_5"]["average"])

    def test_pra(self):
        row=dict(event_id="1",date="2026-11-01T00:00:00Z",completed=True,minutes=30,points=20,rebounds=7,assists=5)
        result=analyze(dict(market="player_points_rebounds_assists",line=30.5,side="Over"),[row],"2026-12-01T00:00:00Z")
        self.assertEqual(result["last_5"]["average"],32)
        self.assertEqual(result["last_5"]["hits"],1)

if __name__=="__main__":
    unittest.main()
