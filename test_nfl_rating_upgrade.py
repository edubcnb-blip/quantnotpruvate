import copy
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

from nfl_rating_upgrade import (TEAMS, VARIANTS, fit, forecast, historical, locked_comparison,
                               read_schedule, metrics, NAMES)


def fixture():
    # Distinct synthetic games, no hidden source or network.
    out=[]
    begin=pd.Timestamp("2023-09-03T17:00:00Z")
    for w in range(40):
        for i in range(16):
            home=TEAMS[(i*2+w)%32]
            away=TEAMS[(i*2+1+w)%32]
            out.append(dict(game_id=f"g{w}-{i}",espn=str(w*16+i),season=2023+w//20,
                            week=w%20+1,kickoff=begin+pd.Timedelta(days=7*w),
                            home_team=home,away_team=away,home_score=24+(i%3),
                            away_score=17+(i%2),location="Neutral" if i==0 else "Home"))
    return pd.DataFrame(out)


class NFLRatingTests(unittest.TestCase):
    def test_no_future_or_embargo_leakage(self):
        d=fixture()
        asof=d.kickoff.iloc[-1]+pd.Timedelta(hours=12)
        changed=d.copy()
        changed.loc[changed.kickoff>asof-pd.Timedelta(hours=24),"home_score"]=999
        for v in VARIANTS:
            a,b=fit(d,asof,v),fit(changed,asof,v)
            self.assertIsNotNone(a)
            np.testing.assert_array_equal(a.team,b.team)
            self.assertEqual(a.hfa,b.hfa)
            self.assertEqual(a.sigma,b.sigma)

    def test_neutral_removes_home_term(self):
        d=fixture()
        m=fit(d,d.kickoff.max()+pd.Timedelta(days=2),"neutral")
        self.assertIsNotNone(m)
        g=d.iloc[[0]].copy()
        g["location"]="Home"
        home,_=forecast(m,g)
        g["location"]="Neutral"
        neutral,p=forecast(m,g)
        self.assertAlmostEqual(float(home[0]-neutral[0]),m.hfa)
        self.assertTrue(0<=p[0]<=1)

    def test_shrinkage_and_insufficient_history(self):
        d=fixture()
        self.assertIsNone(fit(d.iloc[:15],d.kickoff.max()+pd.Timedelta(days=2),"ridge"))
        m=fit(d,d.kickoff.max()+pd.Timedelta(days=2),"ridge")
        self.assertAlmostEqual(float(m.team.sum()),0.0,places=9)

    def test_exact_lock_and_bad_identity(self):
        d=fixture()
        g=d.iloc[-1]
        r=dict(sport="NFL",model_version="v1.6_raw",event_id=g.espn,
               start_utc=g.kickoff.isoformat(),
               prediction_utc=(g.kickoff-pd.Timedelta(hours=2)).isoformat(),
               observed_utc=(g.kickoff-pd.Timedelta(hours=2)+pd.Timedelta(seconds=1)).isoformat(),
               cutoff_utc=(g.kickoff-pd.Timedelta(hours=1)).isoformat(),
               locked=True,verified_crosscheck=True,home=NAMES[g.home_team],away=NAMES[g.away_team],
               final_home_score=g.home_score,final_away_score=g.away_score,raw_home_probability=.6,result="CORRECT")
        self.assertEqual(locked_comparison(d,[r])["matched_non_ties"],1)
        for patch,reason in [({"home":"wrong"},"FINAL_OR_TEAM_MISMATCH"),
                             ({"event_id":"missing"},"EVENT_TIME_MISMATCH"),
                             ({"observed_utc":g.kickoff.isoformat()},"INVALID_LOCK"),
                             ({"verified_crosscheck":False},"FINAL_OR_TEAM_MISMATCH")]:
            self.assertEqual(locked_comparison(d,[dict(r,**patch)])["rejected"],{reason:1})
        self.assertEqual(locked_comparison(d,[r,r])["rejected"],{"DUPLICATE_LOCK":1})
        full={"locked_results":[r],"results":[dict(r,final_identity_verified=True,final_start_utc=r["start_utc"])]}
        self.assertEqual(locked_comparison(d,full)["matched_non_ties"],1)

    def test_schema_invalid_scores_and_duplicate_ids(self):
        raw=dict(game_id="g1",espn="1",season=2024,week=1,game_type="REG",
                 gameday="2024-09-08",gametime="13:00",home_team="LAR",away_team="OAK",
                 home_score=-1,away_score=17,location="Home")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"games.csv"
            pd.DataFrame([raw]).to_csv(p,index=False)
            d=read_schedule(p)
            self.assertEqual((d.home_team.iloc[0],d.away_team.iloc[0]),("LA","LV"))
            self.assertEqual(d.kickoff.iloc[0],pd.Timestamp("2024-09-08T17:00:00Z"))
            self.assertTrue(pd.isna(d.home_score.iloc[0]))
            pd.DataFrame([raw,raw]).to_csv(p,index=False)
            with self.assertRaises(ValueError):read_schedule(p)

    def test_metrics_no_call_is_not_a_win(self):
        m=metrics([.5,.7],[1,1])
        self.assertEqual((m["n"],m["calls"],m["accuracy"]),(2,1,1.0))
        self.assertIsNone(metrics([.5],[1])["accuracy"])

    def test_weekly_matched_samples(self):
        d=fixture()
        r=historical(d,2024,2024)
        self.assertGreater(r["evaluated"],0)
        self.assertEqual(set(v["n"] for v in r["metrics"].values()),{r["evaluated"]})


if __name__=="__main__":unittest.main()
