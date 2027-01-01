"""Tests for coordinator's independent per-sport feature-contract audit."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
# The coverage script accepts the supervised module location in argv[1].
old=sys.argv[:]
sys.argv=[sys.argv[0],str(Path(__file__).resolve().parent.parent/'agent06')]
from sport_feature_coverage import avail,FEATURE_GROUPS,SPORTS
sys.argv=old
class CoverageTests(unittest.TestCase):
    def game(self,s):
        return {'sport':s,'home_stats':{'last_5_win_pct':0.5,'last_10_win_pct':0.4,'hours_since_last_start':48,'home_win_pct':0.6},'away_stats':{'last_5_win_pct':0.4,'last_10_win_pct':0.5,'hours_since_last_start':24,'away_win_pct':0.4},'neutral_site':False}
    def test_each_contract(self):
        for s in SPORTS:
            with self.subTest(sport=s):
                g=self.game(s)
                a=avail(g)
                self.assertTrue(a['recent_form'] and a['rest'] and a['venue_splits'])
                self.assertTrue(all(not a[k] for k in FEATURE_GROUPS[s]))
                g['away_stats']['last_10_win_pct']=None
                self.assertFalse(avail(g)['recent_form'])
    def test_no_guessed_advanced_data(self):
        for s in SPORTS:
            with self.subTest(sport=s):
                g=self.game(s);group,keys=next(iter(FEATURE_GROUPS[s].items()))
                for k in keys:g['home_stats'][k]=1
                self.assertFalse(avail(g)[group])
                for k in keys:g['away_stats'][k]=1
                self.assertTrue(avail(g)[group])
                g['away_stats'][keys[0]]=None
                self.assertFalse(avail(g)[group])
if __name__=='__main__': unittest.main(verbosity=2)
