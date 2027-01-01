"""Produce Jan 1 independent Champion scoped summary from exact evidence files."""
import json,hashlib
from pathlib import Path
from champion_replay import raw_metrics,bootstrap
def load(f):return json.loads(Path(f).read_text())
sp=['NBA','NHL','NFL','NCAAF','NCAAB']
x=load('champion_replay_actual.json');m=load('matchup_receipt_diagnostic_result.json');f=load('feedback_result.json');d=load('error_diagnostic_result.json');i=load('receipt_incremental_diagnostic_result.json')
b=load('ncaab_bias_diagnostic_result.json');p=load('../coordinator/pins.json');z=load('sport_model_component_hashes.json');s=load('snapshot_diagnostic_result.json');r=load('receipt_frozen_replay_result.json')
def slim(k):return {a:b for a,b in k.items() if a !='bins'}
def ci(rows):return bootstrap(rows)
report={'date':'2027-01-01','status':'DIAGNOSTIC_ONLY','main_sha':p['main'],'input_pins':p['files'],'archive_replay':x['replay'],'receipt_replay':{'n':r['actual_verified_first_published_replay'],'matched':r['matching_at_tolerance'],'errors':r['excluded_or_error']},'whole_cohorts':{k:slim(x['cohorts'][k]['metrics']) for k in ('original','locked')},'strict_original_competition_count':0,'official_model_competition_score':None,'roi':None,'drawdown':None,'fitted_new_calibration':False,'forecast_export':s['forecast_status'],'sports':{},'counts':f['counts'],'new_ncaab_bias':b['added_observed']}
for sport in sp:
 rr=[dict(u,day=u['start'][:10]) for u in m['records'] if u['sport']==sport]
 sm=frozenset(u['model_sha256'] for u in rr)
 assert sm=={z[sport]['archive_sha256']}
 gate=next(u for u in f['models'] if u['sport']==sport)
 assert gate['fit_status']=='INSUFFICIENT_VERIFIED_LABELS'
 report['sports'][sport]={'component':z[sport],'original':x['cohorts']['original']['by_sport'][sport],'observed_lock':x['cohorts']['locked']['by_sport'][sport],'receipt_published':{'metrics':raw_metrics(rr),'day_block_ci95':ci(rr),'first_game':min(t['start'] for t in rr),'last_game':max(t['start'] for t in rr)},'confidence_observed':d['diagnostic_locked']['by_sport'][sport],'new_receipt':i['sport_reports'][sport],'receipt_direction':m['sport_reports'][sport],'feedback_gate':gate}
Path('champion_metrics.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
