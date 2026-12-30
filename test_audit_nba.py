import copy
import math
import unittest
import pandas as pd
from audit_nba import nba_box_metrics, examples, assess, normalized, Rating, BOX_KEYS, recover_public_ids

def game(i,h="a",a="b",hs=110,aw=100):
    return dict(sport="NBA",event_id=str(i),date=(pd.Timestamp("2025-10-01",tz="UTC")+pd.Timedelta(days=2*i)).isoformat(),
                home_id=h,away_id=a,home_score=hs,away_score=aw,neutral_site=False)
def box():
    return {"fieldGoalsMade-fieldGoalsAttempted":"40-90","threePointFieldGoalsMade-threePointFieldGoalsAttempted":"10-35",
            "freeThrowsMade-freeThrowsAttempted":"20-25","offensiveRebounds":"10","defensiveRebounds":"30",
            "turnovers":"12","assists":"25","steals":"8","blocks":"5"}

class NbaAuditTests(unittest.TestCase):
    def test_parser_integration(self):
        from audit_boxscores import parse_boxscore
        event=game(1,hs=110,aw=110)
        event["event_id"]="1"
        stats=[dict(name=k,displayValue=v) for k,v in box().items()]
        summary=dict(header=dict(id="1",competitions=[dict(status=dict(type=dict(completed=True)))]),
                     boxscore=dict(teams=[dict(team=dict(id=t),statistics=stats) for t in ("a","b")]))
        out=parse_boxscore("NBA",event,summary)
        self.assertAlmostEqual(out["a"]["efg"],.5)
        self.assertAlmostEqual(out["a"]["possessions"],103)
        self.assertEqual(parse_boxscore("NCAAB",event,summary)["a"].keys(),{"possessions","off_rating","def_rating"})
        summary["header"]["id"]="2"
        self.assertEqual(parse_boxscore("NBA",event,summary),{})
    def test_id_recovery_requires_exact_match(self):
        r=dict(game(1),home="A",away="B"); r.pop("home_id"); r.pop("away_id")
        c=dict(sport="NBA",event_id=r["event_id"],start_utc=r["date"],home="A",away="B",
               final_home_score=r["home_score"],final_away_score=r["away_score"],final_identity_verified=True,
               final_home_id="a",final_away_id="b")
        self.assertEqual(recover_public_ids([r],[c])[0]["home_id"],"a")
        self.assertNotIn("home_id",recover_public_ids([r],[dict(c,final_home_score=900)])[0])
    def test_shooting_and_efficiency(self):
        b=nba_box_metrics({"a":box(),"b":box()},{"a":110,"b":110})["a"]
        self.assertAlmostEqual(b["efg"],.5)
        self.assertAlmostEqual(b["ts"],110/(2*(90+.44*25)))
        self.assertAlmostEqual(b["orb_rate"],.25)
        self.assertAlmostEqual(b["tov_rate"],12/(90+.44*25+12))
        self.assertAlmostEqual(b["possessions"],103)
        self.assertAlmostEqual(b["net_rating"],0)
        self.assertEqual(set(b),set(BOX_KEYS))
    def test_missing_invalid_no_filled_zero(self):
        b=box(); del b["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]
        v=nba_box_metrics({"a":b,"b":box()},{"a":110,"b":110})
        self.assertNotIn("efg",v["a"]);self.assertNotIn("three_pct",v["a"])
        self.assertNotIn("a",nba_box_metrics({"a":box(),"b":box()},{"a":111,"b":110}))
    def test_future_and_target_outcome_do_not_change_features(self):
        rows=[game(i,hs=110 if i%2 else 99,aw=100) for i in range(12)]
        now=pd.Timestamp("2026-01-01",tz="UTC")
        _, original=examples(rows,now)
        changed=copy.deepcopy(rows); changed[7]["home_score"]=80; changed[11]["home_score"]=999
        _, revised=examples(changed,now)
        a={r["event_id"]:r for r in original};b={r["event_id"]:r for r in revised}
        self.assertEqual(a["7"]["x"],b["7"]["x"])
        self.assertEqual(a["7"]["mov_elo"],b["7"]["mov_elo"])
        self.assertNotEqual(a["7"]["actual"],b["7"]["actual"])
        self.assertEqual(a["6"]["x"],b["6"]["x"])
    def test_embargo_and_duplicate(self):
        rows=[game(i) for i in range(6)]
        rows.append(dict(rows[4],home_score=900))
        now=pd.Timestamp("2026-01-01",tz="UTC")
        self.assertNotIn("4",[r["event_id"] for r in normalized(rows,now)])
        self.assertEqual(len(normalized([game(0)],pd.Timestamp("2025-10-01T10:00Z"))),0)
    def test_rating_regression_and_limits(self):
        r=Rating(True);r.r["a"]=1800;r.s["a"]=2025
        self.assertEqual(r.get("a",pd.Timestamp("2025-10-01",tz="UTC")),1725)
        g=normalized([game(0,hs=180,aw=60)],pd.Timestamp("2026-01-01",tz="UTC"))[0]
        r.update(g)
        self.assertTrue(math.isfinite(r.r["a"]))
        self.assertLessEqual(r.r["a"]-1725,60)
    def test_research_cohort_and_models(self):
        rows=[game(i,hs=(105+i%9) if i%3 else 90,aw=100) for i in range(75)]
        now=pd.Timestamp("2026-05-01",tz="UTC")
        b={("NBA",str(i)):{"a":{k:.5 for k in BOX_KEYS},"b":{k:.4 for k in BOX_KEYS}} for i in range(75)}
        report=assess(rows,now,b)
        comp=report["comparisons"]["matchup_lr_vs_base_lr"]
        self.assertGreater(comp["candidate"]["games"],0)
        self.assertEqual(comp["candidate"]["games"],comp["baseline"]["games"])
        self.assertGreater(report["comparisons"]["box_lr_vs_matchup_lr"]["candidate"]["games"],0)
        self.assertEqual(report["comparisons"]["mov_elo_vs_champion"]["candidate"]["games"],0)
        self.assertGreater(report["ridge_classifier"]["games"],0)
    def test_champion_alignment(self):
        rows=[game(i) for i in range(6)]
        r=rows[-1]
        champ=dict(event_id=r["event_id"],start_utc=r["date"],prediction_utc=(pd.Timestamp(r["date"])-pd.Timedelta(hours=2)).isoformat(),
                   model_version="v1.6_raw",model_sha256="same",raw_home_probability=.6,final_identity_verified=True,
                   final_home_id=r["home_id"],final_away_id=r["away_id"],final_home_score=r["home_score"],final_away_score=r["away_score"])
        now=pd.Timestamp("2026-01-01",tz="UTC")
        self.assertEqual(assess(rows,now,champion=[champ])["comparisons"]["mov_elo_vs_champion"]["candidate"]["games"],1)
        self.assertEqual(assess(rows,now,champion=[dict(champ,final_home_id="wrong")])["comparisons"]["mov_elo_vs_champion"]["candidate"]["games"],0)
if __name__=="__main__": unittest.main()
