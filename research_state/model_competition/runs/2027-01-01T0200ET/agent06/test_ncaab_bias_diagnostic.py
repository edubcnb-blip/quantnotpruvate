import json,unittest,hashlib
from pathlib import Path
from ncaab_bias_diagnostic import by_side,key
class BiasEvidence(unittest.TestCase):
 def test_known_fixture(self):
  d=by_side([{'p':.8,'y':0},{'p':.6,'y':1},{'p':.4,'y':0}])
  self.assertEqual(d['home_picks'],2); self.assertEqual(d['actual_home_wins'],1)
  self.assertAlmostEqual(d['accuracy'],2/3);self.assertEqual(d['segments']['confidence_ge_70']['correct'],0)
 def test_actual_source(self):
  with open('../../dec31/agent06/champion_replay_actual.json') as f:o=json.load(f)
  with open('champion_replay_actual.json') as f:n=json.load(f)
  old={key(x) for x in o['cohorts']['locked']['records']}
  rows=[x for x in n['cohorts']['locked']['records'] if x['sport']=='NCAAB' and key(x) not in old]
  with open('ncaab_bias_diagnostic_result.json') as f:r=json.load(f)
  self.assertEqual(r['added_observed']['n'],len(rows));self.assertEqual(r['added_observed']['home_picks'],sum(x['p']>.5 for x in rows))
  self.assertEqual(r['added_observed']['actual_home_wins'],sum(x['y'] for x in rows))
  self.assertEqual(r['added_observed']['segments']['confidence_ge_70']['correct'],sum((x['p']>.5)==bool(x['y']) and max(x['p'],1-x['p'])>=.7 for x in rows))
  self.assertEqual(r['input_sha256']['current_replay'],hashlib.sha256(Path('champion_replay_actual.json').read_bytes()).hexdigest())
if __name__=='__main__':unittest.main(verbosity=2)
