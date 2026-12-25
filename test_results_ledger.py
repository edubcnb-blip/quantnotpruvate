import unittest
from datetime import datetime, timezone
from results_ledger import compare_totals,summarize_totals,summarize_winners

class TotalLedgerTests(unittest.TestCase):
    def test_original_vs_final_and_win_loss(self):
        now=datetime.fromisoformat("2026-12-16T23:00:00+00:00")
        def p(e,est,side=None,line=None,stamp="2026-12-15T10:00:00+00:00"):
            return dict(sport="NBA",event_id=e,home="A",away="B",market="totals",
                        model_version="v1",prediction_utc=stamp,start_utc="2026-12-15T20:00:00+00:00",
                        projected_total=est, line=line,selection=side)
        rows=[p("1",220),p("1",225,"OVER",222,"2026-12-15T12:00:00+00:00"),
              p("2",210,"UNDER",215),p("3",210,"OVER",220),p("4",209),p("5",204)]
        actuals=[dict(sport="NBA",event_id=str(i),date="2026-12-15T20:00:00+00:00",
                      home="A",away="B",home_score=110,away_score=x) for i,x in [(1,120),(2,110),(3,110),(4,109)]]
        result=compare_totals(rows,actuals,now)
        byid={r["event_id"]:r for r in result}
        self.assertEqual(byid["1"]["projected_total"],220)
        self.assertEqual(byid["1"]["line_projected_total"],225)
        self.assertEqual(byid["1"]["actual_total"],230)
        self.assertEqual(byid["1"]["ou_result"],"WIN")
        self.assertEqual(byid["2"]["ou_result"],"LOSS")
        self.assertEqual(byid["3"]["ou_result"],"PUSH")
        self.assertEqual(byid["4"]["ou_result"],"NO_CALL")
        self.assertEqual(byid["5"]["ou_result"],"PENDING")
        self.assertEqual(summarize_totals(result)["wins"],1)
        self.assertEqual(summarize_totals(result)["hit_rate"],.5)
        self.assertEqual(compare_totals([],[],now,result),result)
        self.assertEqual(compare_totals([p("6",220,stamp="2026-12-15T21:00:00+00:00")],actuals,now), [])

    def test_recorded_winner_counts(self):
        now=datetime.fromisoformat("2026-12-16T23:00:00+00:00")
        base=dict(sport="NBA",version="v2",model="LR",prediction_utc="2026-12-15T10:00:00+00:00",
                  start_utc="2026-12-15T20:00:00+00:00",home="A",away="B")
        predictions=[dict(base,event_id="1",raw_home_probability=.8),dict(base,event_id="2",raw_home_probability=.8),
                     dict(base,event_id="3",raw_home_probability=.5),dict(base,event_id="4",raw_home_probability=.8)]
        history=[dict(sport="NBA",event_id=str(i),date="2026-12-15T20:00:00+00:00",
                      home="A",away="B",home_score=h,away_score=a) for i,h,a in [(1,120,100),(2,100,120),(3,120,100)]]
        result=summarize_winners(predictions,history,now)["NBA/v2/LR"]
        self.assertEqual((result["wins"],result["losses"],result["no_call"],result["pending"]),(1,1,1,1))

if __name__=="__main__":
    unittest.main()
