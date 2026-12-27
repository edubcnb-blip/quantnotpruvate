import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from ml_lab_sports_guide import nba_backtest, nfl_backtest, nfl_examples, epa_totals

NOW = "2026-12-28T00:00:00Z"


def nba_fixture():
    t = pd.Timestamp("2025-01-01T00:00Z")
    rows = [dict(game_id=str(i), player_id="p", start_utc=(t+pd.Timedelta(days=i)).isoformat(),
                 observed_utc=(t+pd.Timedelta(days=i,hours=3)).isoformat(),
                 minutes=20 if i<10 else 30, points=10 if i<10 else 15)
            for i in range(11)]
    projections = [dict(game_id="10",player_id="p",projected_minutes=30,
                        observed_utc=(t+pd.Timedelta(days=9,hours=22)).isoformat())]
    return rows, projections


def nfl_fixture():
    games, plays = [], []
    for season, n in ((2024, 94), (2025, 12)):
        start = pd.Timestamp(f"{season}-01-01T00:00Z")
        for i in range(n):
            t = start + pd.Timedelta(days=i*3)
            g = dict(game_id=f"{season}-{i}",season=season,home_team="H",away_team="A",
                     start_utc=t.isoformat(),observed_utc=(t+pd.Timedelta(hours=5)).isoformat(),
                     pbp_complete=True,home_score=31 if i%2 else 14,away_score=20)
            games.append(g)
            for team, factor in (("H",1),("A",-1)):
                for j, typ in enumerate(("pass","run")):
                    plays.append(dict(game_id=g["game_id"], play_id=f"{team}{j}",posteam=team,
                                      play_type=typ,epa=factor*(i%3-.5),qb_scramble=0,sack=0,
                                      qb_kneel=0,qb_spike=0))
    return games, plays


class GuideLab(unittest.TestCase):
    def test_nba_matches_baseline(self):
        g,p = nba_fixture()
        r = nba_backtest(g,p,NOW)
        self.assertEqual(r["scored"],1)
        self.assertEqual(r["last10_points_mae"],5)
        self.assertEqual(r["last10_rate_x_projected_minutes_mae"],0)

    def test_nba_no_actual_minutes_fallback(self):
        g,p = nba_fixture()
        self.assertEqual(nba_backtest(g,[],NOW)["scored"],0)
        p[0]["observed_utc"] = g[-1]["start_utc"]
        self.assertEqual(nba_backtest(g,p,NOW)["scored"],0)

    def test_nba_target_actual_minutes_not_feature(self):
        g,p = nba_fixture()
        a = nba_backtest(g,p,NOW)
        g[-1]["minutes"] = 50
        self.assertEqual(a,nba_backtest(g,p,NOW))

    def test_nba_late_prior_final_and_conflict(self):
        g,p = nba_fixture()
        g[0]["observed_utc"] = g[-1]["observed_utc"]
        self.assertEqual(nba_backtest(g,p,NOW)["scored"],0)
        g,p = nba_fixture()
        with self.assertRaises(ValueError):
            nba_backtest(g,p+[dict(p[0],projected_minutes=25)],NOW)

    def test_nba_duplicates_and_future(self):
        g,p = nba_fixture()
        with self.assertRaises(ValueError):
            nba_backtest(g+[g[0]],p,NOW)
        self.assertEqual(nba_backtest(g,p,NOW),
                         nba_backtest(g+[dict(g[-1],game_id="future",
                         start_utc="2027-01-01T00:00Z",observed_utc="2027-01-01T03:00Z")],p,NOW))

    def test_play_classification(self):
        common=dict(game_id="g",posteam="H",epa=2,qb_scramble=0,sack=0,
                    qb_kneel=0,qb_spike=0)
        plays=[dict(common,play_id="1",play_type="run",qb_scramble=1),
               dict(common,play_id="2",play_type="pass",sack=1,epa=-4),
               dict(common,play_id="3",play_type="run"),
               dict(common,play_id="4",play_type="run",qb_kneel=1),
               dict(common,play_id="5",play_type="no_play"),
               dict(common,play_id="6",play_type="pass",qb_spike=1)]
        self.assertEqual(epa_totals(plays)[("g","H")],[-2,2,2,1])
        with self.assertRaises(ValueError): epa_totals(plays+[plays[0]])

    def test_nfl_heldout_later_season_matched(self):
        g,p = nfl_fixture()
        r = nfl_backtest(g,p,NOW,2025)
        self.assertEqual(r["training_games"],90)
        self.assertEqual(r["scored"],8)
        self.assertEqual(r["candidate"]["samples"],r["baseline"]["samples"])
        self.assertLess(pd.Timestamp(r["latest_training_observation_utc"]),
                        pd.Timestamp("2025-01-01T00:00Z"))
        json.dumps(r,allow_nan=False)

    def test_nfl_ties_not_labels_but_still_history(self):
        g,p = nfl_fixture()
        g[-2]["home_score"] = g[-2]["away_score"]
        r = nfl_backtest(g,p,NOW,2025)
        self.assertEqual(r["ties_excluded"],1)
        self.assertEqual(r["scored"],7)

    def test_nfl_current_game_plays_never_features(self):
        g,p = nfl_fixture()
        rows,_ = nfl_examples(g,p,NOW)
        for play in p:
            if play["game_id"]==g[-1]["game_id"]: play["epa"]=9999
        self.assertEqual(rows,nfl_examples(g,p,NOW)[0])

    def test_nfl_late_pbp_missing_samples_fail_closed(self):
        g,p = nfl_fixture()
        g[-2]["pbp_complete"]=False
        rows,_ = nfl_examples(g,p,NOW)
        self.assertNotIn(g[-1]["game_id"],[r["game_id"] for r in rows])
        g,p = nfl_fixture()
        # One prior observation not available at fourth eligible game's cutoff.
        g[-12]["observed_utc"]="2025-12-30T00:00Z"
        rows,_ = nfl_examples(g,p,NOW)
        self.assertNotIn(g[-8]["game_id"],[r["game_id"] for r in rows])

    def test_nfl_insufficient_history(self):
        g,p = nfl_fixture()
        self.assertEqual(nfl_backtest(g[-12:],p,NOW,2025)["scored"],0)

    def test_cli_rights_gate_and_local_hash(self):
        g,p = nba_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"fixture.json"
            path.write_text(json.dumps(dict(appearances=g,projections=p)))
            cmd = [sys.executable,"ml_lab_sports_guide.py","--as-of",NOW,"--nba-json",str(path)]
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            result = subprocess.run(cmd+["--nba-authorized"],capture_output=True,text=True,check=True)
            report = json.loads(result.stdout)
            self.assertEqual(report["provider_requests"],0)
            self.assertEqual(report["promotion"],"NOT_AUTHORIZED")
            self.assertEqual(len(report["input_sha256"]["nba"]),64)


if __name__ == "__main__":
    unittest.main()
