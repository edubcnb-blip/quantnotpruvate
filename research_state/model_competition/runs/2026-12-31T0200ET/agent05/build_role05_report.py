#!/usr/bin/env python3
"""Independent read-only report assembly; no fitting or network. Run after diagnostic outputs."""
import collections, datetime, gzip, hashlib, json, pathlib
P=pathlib.Path(__file__).resolve().parent
load=lambda n:json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
dump=lambda n,x:(P/n).write_text(json.dumps(x,indent=2)+'\n')
pins=load('../coordinator/pins.json'); tree={x['path']:x for x in load('../coordinator/main_tree.json')['tree']}
for x in pins['files']:
 p=P/'../inputs'/pathlib.Path(x['path']).name
 assert sha(p)==x['sha256'] and blob(p)==x['blob'] and p.stat().st_size==x['bytes']
 assert tree[x['path']]['sha']==x['blob']
prior=load('../../dec30/agent05/challenger_report_v1.0.json')
previous_inventory=load('../../dec30/agent05/inputs/source_proof.json')
sources=[]
for name,local in [('adaptive_v4.py','adaptive_v4.py'),('audit_advanced.py','audit_advanced.py'),('.github/workflows/v4-research.yml','v4-research.yml'),('.github/workflows/main.yml','main.yml')]:
 p=P/'inputs'/local; t=tree[name]
 if blob(p)!=t['sha']: 
  sources.append(dict(path=name,status='CHANGED_NOT_FETCHED',current_blob=t['sha']));continue
 old=next(x for x in previous_inventory if x['path']==name)
 assert sha(p)==old['sha256']
 sources.append(dict(path=name,blob=blob(p),sha256=sha(p),bytes=p.stat().st_size,status='VERIFIED_UNCHANGED'))
receipt_path='research_state/backend_runs/2026-12-31/52918215689.1.json'
receipt=load('../coordinator/52918215689.1.json'); receipt_proof=[]
for n in [receipt_path,receipt['snapshot_path']]:
 p=P/'../coordinator'/pathlib.Path(n).name
 assert blob(p)==tree[n]['sha']
 receipt_proof.append(dict(path=n,blob=blob(p),sha256=sha(p),bytes=p.stat().st_size))
assert receipt_proof[1]['sha256']==receipt['snapshot_sha256']
for k,i in [('outcomes',0),('history',1),('expanded',3)]:assert receipt['sources'][k]['source_sha256']==pins['files'][i]['sha256']
logs=load('fresh_v4_log_evidence.json')
jobs={'163795869083':'52907239483','163813378829':'52912597876','163831792143':'52918215689'}
snapshots=[]
for j,run in jobs.items():
 for ln in logs[j]['lines']:
  if ' V4_SHADOW {' not in ln: continue
  s=json.loads(ln.split(' V4_SHADOW ',1)[1]);snapshots.append(dict(run_id=run,job_id=j,generated_utc=s['generated_utc'],ledger_rows=s['ledger_rows'],paired=sum(v['paired'] for v in s['sports'].values()),production_selected=s['production_selected']))
latest=s
assert latest['sports'].keys()==prior['backend']['shadow']['sports'].keys()
assert all(latest['sports'][k]['paired']==prior['backend']['shadow']['sports'][k]['paired'] for k in latest['sports'])
jobproof=next(x for x in logs['163831792143']['lines'] if 'VERIFIED_DURABLE_RESEARCH_RECEIPT' in x)
assert pins['main'] in jobproof and receipt_path in jobproof
inv={'v4_cache':load('inputs/v4_cache.json')['actions_caches'],'audit_cache':load('inputs/audit_cache.json')['actions_caches'],'new_v4_runs':[{k:r.get(k) for k in ['id','status','conclusion','head_sha','created_at','run_started_at']} for r in load('inputs/v4_runs.json')['workflow_runs']],'artifacts':[{k:r.get(k) for k in ['id','name','digest','created_at','expired','size_in_bytes']} for r in load('inputs/artifacts.json')['artifacts']],'releases_count':len(load('inputs/releases.json')),'tracked_package_candidates':[p for p in tree if ('v4_models/' in p or 'bundle.joblib' in p)],'source_proof':sources,'receipt_proof':receipt_proof,'latest_receipt_publication_log':jobproof}
dump('incremental_inventory_v1.0.json',inv)
fixed=load('fixed_form_diagnostic_v1.0.json'); pv=load('prospective_v1_grade_v1.0.json'); legacy=load('legacy_v2_grade_v1.0.json');match=load('matchup_diagnostic_v1.0.json')
files=['agent05_form_challenger.py','agent05_form_manifest.json','test_agent05_form_challenger.py','agent05_prospective_capture.py','capture_20261227T172756Z.json','check_frozen_challenger.py','OmniQuant_Matchup_Feature_Audit.py','inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json','fixed_form_diagnostic_v1.0.json','prospective_v1_grade_v1.0.json','legacy_v2_grade_v1.0.json','matchup_diagnostic_v1.0.json','fresh_v4_log_evidence.json','incremental_inventory_v1.0.json','gate_output.json','fixed_form_tests.txt','prospective_tests.txt','matchup_tests.txt']
hashes={f:sha(P/f) for f in files}
for f in files[:8]: assert hashes[f]==prior['evidence_sha256'][f],f
assert hashes['agent05_form_challenger.py']==load('agent05_form_manifest.json')['model_sha256']
assert hashes['fixed_form_diagnostic_v1.0.json']==sha(P/'inputs/fixed_form_repeat.json')
sports=['NBA','NHL','NFL','NCAAF','NCAAB']
expanded=load('../inputs/expanded_stats.json')['games']; final=load('../inputs/historical_results.json')['games']; outcomes=load('../inputs/outcome_predictions.json')
coverage={}
for sport in sports:
 ex=[r for r in expanded if r['sport']==sport]; fr=[r for r in final if r['sport']==sport]; fo=[r for r in outcomes['predictions'] if r['sport']==sport]; ints=[r for r in outcomes['intelligence']['predictions'] if r['sport']==sport]
 def allfields(r,fields): return all(r.get(side+'_stats',{}).get(f) is not None for side in ('home','away') for f in fields)
 coverage[sport]={'current_rows':len(ex),'both_form_rest':sum(allfields(r,['last_5_win_pct','last_10_win_pct','hours_since_last_start']) for r in ex),'both_form_rest_and_venue':sum(allfields(r,['last_5_win_pct','last_10_win_pct','hours_since_last_start','home_win_pct','away_win_pct']) for r in ex),'historical_final_rows':len(fr),'missing_final_ids':sum(not(r.get('home_id') and r.get('away_id')) for r in fr),'winner_forecasts':sum(r['status']=='RESEARCH_FORECAST' for r in fo),'unavailable':sum(r['status']!='RESEARCH_FORECAST' for r in fo),'model_version_counts':dict(collections.Counter(r['model_version'] for r in fo)),'estimator_counts':dict(collections.Counter(r['model'] for r in fo)),'schedule_verified':sum(r['validation'].get('schedule_verified') is True for r in ints),'summary_verified':sum(r['validation'].get('summary_verified') is True for r in ints),'injury_report_groups_available':sum(bool(r['validation'].get('injury_report_groups')) for r in ints),'validated_historical_advanced_replay_rows':None}
task={'05.01':'BLOCKED original frozen artifact not recovered; existence elsewhere unknown','05.02':'BLOCKED original bundle SHA unknown; cache version is not byte SHA','05.03':'BLOCKED original and replacement training-data cutoff unverified','05.04':'BLOCKED original bundle unavailable; Dec28 replacement restores in backend, not accessible as bytes to this agent','05.05':'BLOCKED original/exact replacement; separate research test suite passed','05.06':'BLOCKED exact original/replacement replay; separate research fixed-form retrospective replay executed','05.07':'BLOCKED strict timestamped walk-forward inputs missing','05.08':'BLOCKED original strict leakage certification; no-fit diagnostics performed independent date/identity/lock controls','05.09':'PARTIAL 109 unchanged replacement log pairs, separate research metrics; official null','05.10':'PARTIAL this handoff ready; remote versioned append/readback by coordinator pending'}
r={'date':'2026-12-31','report_version':'1.0','role':'05','assignment':'Original frozen Challenger recovery and eligible replay only; separate authorized non-fitting research','status':'BLOCKED_ORIGINAL','pinned_main':pins['main'],'inputs':pins['files'],'model':'adaptive_v4_shadow_1','challenger_bundle_sha256':None,'training_cutoff_utc':None,'strict_paired_games':0,'strict_score':None,'metrics':{k:None for k in ('log_loss','brier','roi','accuracy','calibration','drawdown')},'repository_access':{'inventory':'public scoped GET succeeded','cache_metadata_accessible':True,'original_bundle_bytes_accessible':False,'original_bundle_exists':'UNKNOWN','original_cutoff_verified':False,'replacement_bundle_bytes_accessible':False,'replacement_is_dec28_Torch_training':True},'actions_inventory':inv,'backend':{'original_frozen_verified':False,'shadow':latest,'cumulative_snapshots':snapshots,'replacement_trained_utc':'2026-12-28T05:13:03.955842Z','replacement_expired_utc':'2026-12-30T05:13:03.955842Z','replacement_stale_at_latest':True,'replacement_model_sha256':None,'replacement_training_cutoff_utc':None,'replacement_offline_replayed':False,'production_selected':0,'latest_receipt':receipt,'receipt_proof':receipt_proof,'live_model_counts':{'v1.6_raw':sum(v['winner_forecasts'] for v in coverage.values())},'live_sport_counts':{k:v['winner_forecasts'] for k,v in coverage.items()}},'separate_research':{'fixed_form':fixed,'prospective_v1':{k:pv[k] for k in ['graded_count','pending_count','excluded_count','paired_count','metrics','by_sport','source_sha256']},'legacy_v2':{k:legacy[k] for k in ['graded_count','pending_count','excluded_count','paired_count','metrics','by_sport','source_sha256','excluded','pending']},'matchup':{k:match[k] for k in ['scope','warning','fixed_weights','source_finals','rejected','sports','input_sha256']},'coverage':coverage,'current_snapshots_not_historical_proof':True,'sport_specific_timed_advanced_inputs_for_strict_replay_verified':False},'test_counts':{'fixed_form':25,'capture_grade':15,'matchup':7,'total_passed':47,'failures':0},'gate':load('gate_output.json'),'gate_exit':int((P/'gate_exit.txt').read_text()),'gate_warning':'prior_report_consistent false reflects 109 previous log-only replacement pairs versus zero strict pairs; no private ledger accessed and no official score','evidence_sha256':hashes,'task_status':task,'promotion_recommendation':'KEEP_CHAMPION; no official score; no stale replacement routing; owner NBA/NHL TRACK_ONLY research only when fresh verified package accessible','blockers_eta':'No defensible ETA for original bytes, cutoff or archival prerequisites. On verified delivery, check hashes/cutoffs and execute eligible replay within next authorized session.'}
dump('challenger_report_v1.0.json',r)
def metric(v):return f"{100*v['accuracy']:.2f}% / {v['brier']:.6f} / {v['log_loss']:.6f}"
def mece(v):return metric(v)+f" / ECE {v['ece_10']:.6f}"
lines=['# Agent 05 independent Challenger report — 2026-12-31 v1.0','Assignment: original frozen Challenger read-only recovery and eligible replay; separate authorized fixed-form, legacy, and NBA/NHL non-fitting diagnostics. No training, deployment, paid calls, private ledger or wagers. Dec31 authorized window.','Pinned main '+pins['main']+'; independently verified SHA256 and Git blob hashes:']
lines += [f"- {x['path']}: blob {x['blob']}; SHA256 {x['sha256']}; {x['bytes']} bytes" for x in pins['files']]
lines += ['','## Original frozen: BLOCKED','No original bundle/hash/training cutoff or strict timestamped feature archive accessible. Original existence elsewhere unknown (not proof of destruction). Scoped public GitHub GET inventory succeeded; original model bytes not accessible. Strict pairs 0, all six metrics null, no score or promotion. Gate exited 2; 109 prior log-only replacement pairs versus zero strict evidence explains false prior consistency indicator. No private ledger read. Since Dec30 no new matching artifact: one Dec28 cache id12849107581, key omniquant-v4-trained-2026-12-28, 635328 bytes, accessed Dec31 06:46:35Z; separate audit cache12849075850. Cache version is not a byte hash. No release, only audit artifact18023023077 (scorecard, not model). Fresh V4 workflow run52753252182, window job163275240419: 2026-12-30T12:48:37.4000166Z Outside approved overnight window; training deferred. Train and verify skipped; green gate not training. No old sweep.','', '## Separate replacement (Dec28 package, logged only)','Prior verified run52229515327/job161514448137 trained 2026-12-28T05:13:03.955842Z with Torch; NBA483/NHL623/NFL228/NCAAF92/NCAAB1774 training games. Contents SHA/cutoff unverified, no strict eligible OOS scoring independent of logs. Source adaptive_v4.py unchanged at SHA256 927fb87fc8baf931a27457c5dc86b79f3e089a1e6a4f01fd1cf2935696a4d99f: MAX_AGE=48h, expired Dec30 05:13:03.955842Z. Restore does not renew age. Fresh backend logs show same replacement and audit cache restored; no selected V4. Cumulative log cohorts, not independent increments:']
lines += [f"- run {s['run_id']}/job {s['job_id']} @ {s['generated_utc']}: {s['ledger_rows']} ledger rows, {s['paired']} pairs, {s['production_selected']} selected." for s in snapshots]
lines += ['', '|Sport|Pairs|Champion accuracy/Brier/log loss|Dec28 replacement accuracy/Brier/log loss|','|---|---:|---|---|']
for k in sports:
 v=latest['sports'][k]; c=v['cohorts'][0]; lines.append(f"|{k}|{v['paired']}|{metric(c['champion'])}|{metric(c['challenger'])}|")
lines += ['','109 pairs unchanged from Dec30; all CIs null, calibrated n=0, KEEP_CHAMPION. NBA/NHL worse in all three metrics. No strict ROI/drawdown, promotion, or exact replacement replay. Dec28 retrospective NBA170/NHL181 holdouts were candidate methods, not exact restored package.','Read-only routing check: tracked v4_promotion.json absent; run_backend.py routes only when reviewed approval path exists, code then requires matching review, passing cohort gate and fresh paired candidate, else falls back. No evidence of activated separate owner-trial router on pinned main; 0 actual V4 selections. Current public export 256 forecasts (NBA25/NHL27/NFL3/NCAAF11/NCAAB190) all v1.6_raw; 14 NCAAB unavailable. All TRACK_ONLY. Owner NBA/NHL only research trial still requires fresh verified package and separate research channel; no official promotion.','Latest job publication proof: '+jobproof]
lines += [f"- receipt proof {v['path']}: blob {v['blob']}; SHA256 {v['sha256']}" for v in receipt_proof]
lines += ['', '## Separate no-fit fixed-form replay (25 tests passed; repeated byte-identical)','Retrospective original and observed-lock cohorts overlap; do not sum. Not strict PIT, no ROI/drawdown. Accuracy ties half; no model change.']
for k in ('original','locked'):
 c=fixed['report']['cohorts'][k]['overall']; old=prior['separate_research']['fixed_form']['report']['cohorts'][k]['overall']['champion']['n']
 lines.append(f"- {k}: n={c['champion']['n']} (+{c['champion']['n']-old} vs Dec30); Champion {mece(c['champion'])}; fixed form {mece(c['challenger'])}. UTC days 2026-12-22–31.")
lines += ['', '|Sport|Observed-lock n|Champion accuracy/Brier/LL|Form accuracy/Brier/LL|Original n|','|---|---:|---|---|---:|']
for k in sports:
 a=fixed['report']['cohorts']['locked']['by_sport'][k];b=fixed['report']['cohorts']['original']['by_sport'][k];lines.append(f"|{k}|{a['champion']['n']}|{metric(a['champion'])}|{metric(a['challenger'])}|{b['champion']['n']}|")
lines += ['','NBA observed-lock fixed form improves accuracy and losses on 52 games; original cohort 62 has lower accuracy and better probability losses. NHL not improved; small samples and no strict timing prevent certification.','','## Separate prospective capture/legacy grading (15 tests passed)','V1 two-event capture both graded unchanged (NBA miss, NHL win); Champion and form 50% each, form worse Brier .370114 vs .269944 and LL .949523 vs .734091. Legacy v2 137 graded unchanged, 1 pending NCAAB 401922289, 2 excluded NCAAB 401911067 and 401921196 due to final identity ambiguous/changed. Legacy accuracy 71.53%, four ties half, Brier .193792 LL .564534 ECE .169100; no paired Champion/market or exact v2 source proof. Never pool overlapping versions.','', '|Sport|Legacy graded|Accuracy|','|---|---:|---:|']
for k in sports:
 c=legacy['by_sport'][k]['challenger'];lines.append(f"|{k}|{c['n']}|{100*c['accuracy']:.2f}%|")
lines += ['','## Independent sport feature coverage and no-fit H2H/recency proxy (7 tests passed)','Current snapshots not historical pregame proof. No name guessing; strict advanced feature evidence not verified.']
lines += ['','| Sport | Current rows | Both form/rest | Both form/rest/venue | Missing final IDs | Summary/injury-group |','|---|---:|---:|---:|---:|---:|']
for k in sports:
 c=coverage[k];lines.append(f"|{k}|{c['current_rows']}|{c['both_form_rest']}|{c['both_form_rest_and_venue']}|{c['missing_final_ids']}/{c['historical_final_rows']}|{c['summary_verified']}/{c['injury_report_groups_available']}|")
lines += ['','Zero confirmed lineups across current 270; 52 NBA/NHL all schedule-only, no summaries or injury groups. Current season/form/rest/venue fields do not prove archived pregame data. audit_advanced.py has independent sport metrics and ratings, timestamped team/event/start requirement and observation in 24h before cutoff; no accessible strict advanced evidence. Five independent feature schemas/versions/validation gates should remain separate: NBA pace/efficiency/four factors/lineups; NHL xG/shot/goalie/special teams; NFL EPA/QB/pressure/turnovers/weather; NCAAF opponent-adjusted efficiency/conference/QB/optouts; NCAAB efficiency/four factors/tempo/tier/roster. Unverified fields no imputation from names/history, no shared coefficients, no new fits. Example final-start proxy illustrative 20% recency/10% shrunk H2H rerun on changed rows (not deployed):']
for k in ('NBA','NHL'):
 s=match['sports'][k]; a=s['all'];lines.append(f"- {k}: paired {a['champion']['n']}; both sides form {s['recent_form_available']['champion']['n']}; H2H {s['h2h_available']['champion']['n']}; Champion {metric(a['champion'])}; form {metric(a['form20'])}; H2H {metric(a['h2h10'])}; both {metric(a['both'])}.")
lines += ['','No statistically defensible added feature benefit; tiny actual coverage, final-start proxy only. Prioritize timestamped source archive and verified stable team IDs, then per-sport ablation on same games (no arbitrary production weights).','','## Executed commands (47 passing tests; no failures)']
O=pins['files'][0]['sha256'];F=pins['files'][1]['sha256'];C=pins['main']; M=hashes['agent05_form_challenger.py']
lines += ['    python check_frozen_challenger.py --bundle recovered/v4_models/bundle.joblib --manifest recovered/v4_models/manifest.json --ledger recovered/backend_state/v4_ledger.json --evidence ../../dec30/agent05/challenger_report_v1.0.json # exit 2; local path absent; no private ledger read',
"    python -m unittest discover -s . -p 'test_agent05_form_challenger.py' -v",
f"    python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 {M} --outcomes-sha256 {O} --finals-sha256 {F} > fixed_form_diagnostic_v1.0.json",
f"    python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 {M} --outcomes-sha256 {O} --finals-sha256 {F} > inputs/fixed_form_repeat.json # repeated result, already compared byte-for-byte",
'    python agent05_prospective_capture.py test',
f"    python agent05_prospective_capture.py grade --capture capture_20261227T172756Z.json --capture-sha256 {hashes['capture_20261227T172756Z.json']} --finals ../inputs/historical_results.json --finals-sha256 {F} --source-commit {C} --output prospective_v1_grade_v1.0.json",
f"    python agent05_prospective_capture.py grade --capture inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 {hashes['inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json']} --finals ../inputs/historical_results.json --finals-sha256 {F} --source-commit {C} --output legacy_v2_grade_v1.0.json",
'    python OmniQuant_Matchup_Feature_Audit.py --self-test',
'    python OmniQuant_Matchup_Feature_Audit.py --outcomes ../inputs/outcome_predictions.json --history ../inputs/historical_results.json --output matchup_diagnostic_v1.0.json > matchup_summary.json',
'    python build_role05_report.py',
'','Scoped GitHub GET actions/cache prefix metadata, V4 workflow runs and job listing, artifacts/releases, and backend job log retrieval (stored evidence). No remote write. SHA256 proof:']
lines += [f"- {k}: {v}" for k,v in hashes.items()]
lines += ['', '## Punch-out IDs / handoff']+[f"- {k}: {v}" for k,v in task.items()]
lines += ['', 'No defensible availability ETA for external bundle/cutoff/archive, no retraining. When recovered, hash/cutoff verification and eligible replay next authorized session. Keep original official Challenger competition blocked. Separate trial only fresh verified package. Agent07 independent validation and Agent08 remote versioned append/readback remain outside this role’s local report.']
(P/'challenger_report_v1.0.md').write_text('\n'.join(lines)+'\n')
print('READY',sha(P/'challenger_report_v1.0.json'),sha(P/'challenger_report_v1.0.md'))
