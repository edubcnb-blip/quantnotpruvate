#!/usr/bin/env python3
"""Build compact public-safe evidence summary from executed independent QA; no fits or writes to repository."""
import json,hashlib,zipfile,sys
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
D=P.parent
def j(n):return json.loads((P/n).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
qa=j('qa_replay.json');fixed=j('qa_fixed_form.json');v1=j('qa_capture_v1_grade.json');v2=j('qa_legacy_v2_grade.json')
ctx=j('qa_archived_context.json');gates=j('qa_feedback_time_gates.json');assert gates['counts']==ctx['counts'] and gates['by_sport']==ctx['by_sport']
c=j('qa_crosscheck.json'); assert c['champion_metrics_and_ci_fields_compared']==156 and c['feedback_byte_identical']
shadow_str=next(s.split('V4_SHADOW ',1)[1] for s in j('job_163831792143_evidence.json')['lines'] if ' V4_SHADOW {' in s)
shadow=json.loads(shadow_str);assert shadow['production_selected']==0 and shadow['production']=='UNCHANGED'
role05=json.loads((D/'agent05/fresh_v4_log_evidence.json').read_bytes())
role05_s=next(x.split('V4_SHADOW ',1)[1] for x in role05['163831792143']['lines'] if ' V4_SHADOW {' in x)
assert json.loads(role05_s)==shadow
cohorts=shadow['sports'];shadow_stats={}
for s,x in cohorts.items():
 assert len(x['cohorts'])==1
 a=x['cohorts'][0]
 assert a['graded']==x['paired'] and a['eligible_for_review'] is False
 shadow_stats[s]={k:a[k] for k in ('model_set','graded','champion','challenger','paired','status')}
active=json.loads((D/'inputs/outcome_predictions.json').read_bytes());model_counts=Counter((r['sport'],r.get('model'),r.get('status')) for r in active['predictions'])
tree=json.loads((D/'coordinator/main_tree.json').read_bytes());approval=[x['path'] for x in tree['tree'] if 'v4_promotion' in x['path'] or 'owner_trial' in x['path']];assert not approval
spec={'NBA':'LR','NHL':'RF','NFL':'RF','NCAAF':'RF','NCAAB':'RF'}
with zipfile.ZipFile(D/'inputs/models.zip') as z:
 hashes={s:{'model':k,'file_sha256':sha(z.read(next(n for n in z.namelist() if Path(n).name==f'{s}_{k}.joblib')))} for s,k in spec.items()}
f_coh=fixed['report']['cohorts']
prior=(P/'prior_scorecard.remote.json').read_bytes();new=(P/'cumulative_scorecard_v1.0.json').read_bytes()
start=prior.index(b'  "runs": [\n')+len(b'  "runs": [\n');end=prior.index(b'\n  ],\n  "cumulative"',start)
assert prior[start:end]==new[start:end]
prior_runs=json.loads(prior)['runs'];old_count=len(prior_runs);assert old_count==6 and prior_runs==json.loads(new)['runs'][:-1] 
files=['qa_replay.json','qa_crosscheck.json','qa_challenger_gate.json','qa_fixed_form.json','qa_capture_v1_grade.json','qa_legacy_v2_grade.json','qa_matchup_diagnostic.json','qa_matchup_ablation.json','qa_feedback_inspect.json','qa_feedback_result.json','qa_feedback_time_gates.json','qa_archived_context.json','qa_feedback_selected_readback.json','qa_receipt_frozen_replay.json','cumulative_scorecard_v1.0.json']
tests={'normalization_assertions':qa['normalization_unit_tests_passed'],'fixed_form':25,'prospective_wrapper':15,'matchup':7,'feedback_selftest':9}
for name,nn in (('fixed_form_tests.txt',25),('prospective_tests.txt',15),('matchup_tests.txt',7),('feedback_selftest.txt',9)):
 assert f'Ran {nn} tests' in (P/name).read_text() and '\nOK' in (P/name).read_text()
summary=dict(scope='INDEPENDENT_ROLE_07_DEC31',protocol='v1.0',strict_competition_pairs=0,strict_score=None,promotion_eligible=False,champion={'source':qa['source_sha256'],'source_git_blobs':qa['git_blob_sha1'],'model_members_sha256':hashes,'exact_archive_replay':{stage:{'rows':x['replayed'],'exact_matches':x['exact_matches_1e_10'],'max_error':x['max_abs_error'],'eligible':x['aggregate_diagnostic'],'excluded':x['excluded_after_replay'],'diagnostic_by_sport':x['by_sport']} for stage,x in qa['cohorts'].items()},'strictly_verified_timely_locks':0,'timestamp_timely_diagnostic_count':qa['cohorts']['locked']['timely_confirmation_count'],'same_event_original_vs_locked':qa['same_event_original_vs_locked']},
  replacement_V4={'evidence_source':'READ_ONLY_BACKEND_LOG_ONLY','run':'52918215689','job':'163831792143','separate_replacement_not_original':True,'cache_id':12849107581,'original_frozen_gate':j('qa_challenger_gate.json'),'fresh_v4_window':{'run':'52753252182','job':'163275240419','train':'SKIPPED','verify':'SKIPPED'},'new_replacement_artifacts_from_fresh_runs':0,'production_selected':0,'owner_trial_approval_paths':approval,'model_counts':{'/'.join(k):v for k,v in model_counts.items()},'paired_by_sport':shadow_stats},
  fixed_form_diagnostics={'source_sha256':fixed['model_sha256'],'original_and_observed_locked':{k:{'by_sport':v['by_sport'],'overall':v['overall']} for k,v in f_coh.items()},'capture_v1':{k:v1[k] for k in ('source_sha256','graded_count','pending_count','excluded_count','metrics')},'legacy_v2':{k:v2[k] for k in ('source_sha256','graded_count','pending_count','excluded_count','metrics','by_sport')},'capture_overlap':c['overlapping_full_identity_events'],'valid_strict_quotes':c['strict_1800s_quote_pairs'],'matchup_ablation':j('qa_matchup_ablation.json')},
  feedback={'scope':'SEPARATE_RESEARCH_ONLY','source_sha256':j('qa_feedback_result.json')['source_sha256'],'manifest_sha256':ctx['verified_manifest_sha256'],'as_of':ctx['as_of'],'seed_130_unchanged':ctx['seed_130_entries_unchanged'],'counts':ctx['counts'],'time_gates_and_classes':ctx['by_sport'],'archived_context_coverage':ctx['archived_context_coverage'],'new_remote_selected_receipts_verified':len(j('qa_feedback_selected_readback.json')),'fit_performed':False},
  actual_first_published_forecast_replay=j('qa_receipt_frozen_replay.json'),
  tests={'executed':tests,'total_assertions_and_tests':sum(tests.values()),'champion_metric_ci_endpoint_crosscheck':156,'role05_output_equivalence_excluding_timestamp':True,'role06_feedback_byte_equal':True},
  scorecard={'prior_sha256':sha(prior),'prior_git_blob':git(prior),'new_sha256':sha(new),'new_git_blob':git(new),'prior_run_count':old_count,'added_run_count':1,'previous_serialized_run_objects_unchanged':True,'status':'LOCAL_READY_AWAITING_COORDINATOR_REMOTE_PUBLISH_AND_READBACK'},
  public_evidence_file_sha256={n:sha((P/n).read_bytes()) for n in files})
print(json.dumps(summary,indent=2,allow_nan=False))
