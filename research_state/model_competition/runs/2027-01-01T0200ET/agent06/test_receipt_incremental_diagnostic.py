#!/usr/bin/env python3
"""Checks append-only actual evidence; separate per-sport research; no model fit."""
import json,unittest,hashlib,sys,subprocess
from pathlib import Path
from collections import Counter
from receipt_incremental_diagnostic import PINS,read,diagnostic,receipt_key
BASE=Path(__file__).resolve().parent
INPUTS=[BASE/'../../dec31/agent06/matchup_receipt_diagnostic_result.json',BASE/'matchup_receipt_diagnostic_result.json',BASE/'../../dec31/agent06/champion_replay_actual.json',BASE/'champion_replay_actual.json',BASE/'../inputs/outcome_predictions.json',BASE/'feedback_result.json']
class Evidence(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old,cls.new,cls.orp,cls.nrp,cls.src,cls.feedback=[read(p,s) for p,s in zip(INPUTS,PINS,strict=True)]
  cls.d=diagnostic(cls.old,cls.new,cls.orp,cls.nrp,cls.src,cls.feedback)
 def test_append_exact_no_revisions(self):
  self.assertEqual((self.d['previous_records'],self.d['current_records'],self.d['unchanged_prior'],self.d['new_records'],self.d['removed_records'],self.d['revised_prior']),(223,284,223,61,0,0))
 def test_new_receipts_exact_event_probabilities_match_new_locks(self):
  old={receipt_key(x) for x in self.old['records']}
  recent={(x['sport'],str(x['event_id']),x['start']):(x['p'],x['y']) for x in self.new['records'] if receipt_key(x) not in old}
  older={(x['sport'],str(x['event_id']),x['start_utc']) for x in self.orp['cohorts']['locked']['records']}
  locks={(x['sport'],str(x['event_id']),x['start_utc']):(x['p'],x['y']) for x in self.nrp['cohorts']['locked']['records'] if (x['sport'],str(x['event_id']),x['start_utc']) not in older}
  self.assertEqual(locks.keys(),recent.keys())
  for k in locks:
   self.assertEqual(locks[k][1],recent[k][1]);self.assertLessEqual(abs(locks[k][0]-recent[k][0]),1e-10)
 def test_independent_sport_counts(self):
  self.assertEqual({s:v['added'] for s,v in self.d['sport_reports'].items()},{'NBA':9,'NHL':8,'NFL':1,'NCAAF':4,'NCAAB':39})
 def test_gate_and_class_deficits(self):
  for s,v in self.d['sport_reports'].items():
   self.assertGreater(v['additional_verified_labels_to_count_gate'],0)
   self.assertGreaterEqual(v['additional_away_labels_to_class_gate'],0)
   self.assertEqual(v['fit_status'],'INSUFFICIENT_VERIFIED_LABELS')
   self.assertIsNone(v['paired_raw']);self.assertIsNone(v['paired_calibrated'])
 def test_misses_known_pregame_not_causal(self):
  for r in self.d['newly_graded_nba_nhl_misses']:
   self.assertNotEqual(r['predicted_winner'],r['actual_winner']);self.assertTrue(r['separate_receipt_matched'])
   self.assertIs(r['publication_verified'],False)
  self.assertEqual({r['event_id']:r['directions_consistent_with_actual_result'] for r in self.d['newly_graded_nba_nhl_misses']},{'401910230':['last5_win_pct_diff','last10_win_pct_diff','venue_splits_diff'],'401910233':['last5_win_pct_diff','last10_win_pct_diff','venue_splits_diff','basketball_raw_margin_diff'],'401910234':['last5_win_pct_diff','last10_win_pct_diff','venue_splits_diff'],'401893041':['last5_win_pct_diff','last10_win_pct_diff']})
 def test_hash_fail_closed(self):
  with self.assertRaises(ValueError):read(INPUTS[1],PINS[0])
if __name__=='__main__':unittest.main(verbosity=2)
