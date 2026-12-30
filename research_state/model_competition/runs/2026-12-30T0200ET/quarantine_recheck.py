#!/usr/bin/env python3
"""Recheck former Dec26 quarantines against current public archived outcomes. No new grades."""
import argparse, collections, hashlib, json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('prior');p.add_argument('outcomes');p.add_argument('finals');p.add_argument('output');args=p.parse_args()
def load(path):return json.loads(Path(path).read_bytes())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
prior=load(args.prior); o=load(args.outcomes); f=load(args.finals)
result={'inputs':{str(k):sha(k) for k in [args.prior,args.outcomes,args.finals]},'scope':'DIAGNOSTIC_RECHECK_ONLY; same-event schedule mismatches remain excluded; never settle or change any row','cohorts':{}}
for cohort in ('results','locked_results'):
 rows=[]
 for before in prior['diagnosis'][cohort]['regressions']:
  same=[r for r in o[cohort] if str(r['event_id'])==str(before['event_id']) and r['sport']==before['sport']]
  matches=[r for r in same if r['start_utc']==before['prior_schedule_utc']]
  assert len(matches)==1, (cohort,before['event_id'],len(matches))
  r=matches[0]; finals=[g for g in f['games'] if str(g['event_id'])==str(r['event_id']) and g['sport']==r['sport']]
  exact=[g for g in finals if g['start_utc']==r['start_utc'] and g['home']==r['home'] and g['away']==r['away']]
  rows.append({'event_id':r['event_id'],'sport':r['sport'],'prior_grade':before['previous_result'],'dec26_grade':before['current_result'],'current_grade':r['result'],'original_start_utc':r['start_utc'],'current_final_identity_verified_flag':r.get('final_identity_verified'),'current_final_start_utc':r.get('final_start_utc'),'current_previous_grade':r.get('previous_grade',{}).get('result') if isinstance(r.get('previous_grade'),dict) else None,'exact_schedule_and_orientation_final':bool(exact),'same_event_final_rows':[{'start_utc':g['start_utc'],'reversed_names':g['home']==r['away'] and g['away']==r['home']} for g in finals]})
 result['cohorts'][cohort]={'count':len(rows),'current_grade_counts':dict(collections.Counter(r['current_grade'] for r in rows)),'exact_matches':sum(r['exact_schedule_and_orientation_final'] for r in rows),'rows':rows}
Path(args.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
for k,v in result['cohorts'].items():print(k,v['count'],v['current_grade_counts'],'exact_matches',v['exact_matches'])
