#!/usr/bin/env python3
"""Build dated read-only Agent05 evidence from actually executed diagnostic and inventory outputs."""
import collections,hashlib,json,pathlib,datetime
P=pathlib.Path(__file__).resolve().parent
load=lambda n:json.loads((P/n).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
dump=lambda n,d:(P/n).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
pins=load('../coordinator/pins.json');tree={v['path']:v for v in load('../coordinator/main_tree.json')['tree']}
prior=load('../../dec31/agent05/challenger_report_v1.0.json')
for x in pins['files']:
 p=P/'../inputs'/pathlib.Path(x['path']).name
 assert sha(p)==x['sha256'] and blob(p)==x['blob']==tree[x['path']]['sha'] and p.stat().st_size==x['bytes']
sources=load('source_proof.json')
for x in sources:
 p=P/'inputs'/pathlib.Path(x['path']).name
 assert blob(p)==x['blob']==tree[x['path']]['sha'] and sha(p)==x['sha256']
receipt=load('inputs/53100944503.1.json')
assert sources[-1]['sha256']==receipt['snapshot_sha256']
for k,i in [('outcomes',0),('history',1),('expanded',3)]:assert receipt['sources'][k]['source_sha256']==pins['files'][i]['sha256']
logs=load('fresh_v4_log_evidence.json'); runs={'164404617087':'53091746057','164419098987':'53096347730','164433583342':'53100944503'}
snapshots=[]; latest=None
for j,run in runs.items():
 ls=[l for l in logs[j]['lines'] if ' V4_SHADOW {' in l];assert len(ls)==1
 latest=json.loads(ls[0].split(' V4_SHADOW ',1)[1])
 snapshots.append(dict(run_id=run,job_id=j,generated_utc=latest['generated_utc'],ledger_rows=latest['ledger_rows'],paired=sum(v['paired'] for v in latest['sports'].values()),production_selected=latest['production_selected']))
assert latest is not None
assert all(latest['sports'][s]['paired']==prior['backend']['shadow']['sports'][s]['paired'] for s in latest['sports'])
assert all(latest['sports'][s]['cohorts']==prior['backend']['shadow']['sports'][s]['cohorts'] for s in latest['sports'])
jobproof=next(l for l in logs['164433583342']['lines'] if 'VERIFIED_DURABLE_RESEARCH_RECEIPT' in l)
assert pins['main'] in jobproof and 'research_state/backend_runs/2027-01-01/53100944503.1.json' in jobproof
v4run=next(x for x in load('inputs/v4_runs.json')['workflow_runs'] if x['id']==52969521875)
jobs=load('inputs/fresh_jobs_summary.json')
assert {r['name']:r['conclusion'] for r in jobs['52969521875']}=={'window':'success','verify':'skipped','train':'skipped'}
windowlog=next(l for l in logs['164001775954']['lines'] if l.endswith('Z Outside approved overnight window; training deferred.'))
inv={'fetch_status':load('inputs/inventory_fetch_status.json'),'v4_cache':load('inputs/v4_cache.json')['actions_caches'],'audit_cache':load('inputs/audit_cache.json')['actions_caches'],'new_v4_runs':[{k:v4run.get(k) for k in ['id','status','conclusion','head_sha','created_at','run_started_at']}],'v4_jobs':jobs['52969521875'],'window_log':windowlog,'artifacts':[{k:r.get(k) for k in ['id','name','digest','created_at','expired','size_in_bytes']} for r in load('inputs/artifacts.json')['artifacts']],'releases_count':len(load('inputs/releases.json')),'tracked_package_candidates':[p for p in tree if 'v4_models/' in p or 'bundle.joblib' in p],'source_proof':sources[:-2],'receipt_proof':sources[-2:],'latest_receipt_publication_log':jobproof}
dump('incremental_inventory_v1.0.json',inv)
fixed=load('fixed_form_diagnostic_v1.0.json');pv=load('prospective_v1_grade_v1.0.json');legacy=load('legacy_v2_grade_v1.0.json');match=load('matchup_diagnostic_v1.0.json');rf=load('receipt_fixed_form_v1.0.json')
immutable=['agent05_form_challenger.py','agent05_form_manifest.json','test_agent05_form_challenger.py','agent05_prospective_capture.py','capture_20261227T172756Z.json','check_frozen_challenger.py','OmniQuant_Matchup_Feature_Audit.py','inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json']
files=immutable+['fixed_form_diagnostic_v1.0.json','prospective_v1_grade_v1.0.json','legacy_v2_grade_v1.0.json','matchup_diagnostic_v1.0.json','fresh_v4_log_evidence.json','incremental_inventory_v1.0.json','gate_output.json','fixed_form_tests.txt','prospective_tests.txt','matchup_tests.txt','receipt_fixed_form.py','receipt_fixed_form_v1.0.json','receipt_fixed_form_tests.txt','execute_diagnostics.sh','source_proof.json','fetch_inventory.py','fetch_fresh_jobs.py','verify_pins_and_sources.py']
hashes={f:sha(P/f) for f in files}
for f in immutable:assert hashes[f]==prior['evidence_sha256'][f],f
assert hashes['agent05_form_challenger.py']==load('agent05_form_manifest.json')['model_sha256']
assert hashes['fixed_form_diagnostic_v1.0.json']==sha(P/'inputs/fixed_form_repeat.json')
sports=('NBA','NHL','NFL','NCAAF','NCAAB')
expanded=load('../inputs/expanded_stats.json')['games'];finals=load('../inputs/historical_results.json')['games'];o=load('../inputs/outcome_predictions.json')
coverage={}
for s in sports:
 ex=[r for r in expanded if r['sport']==s];fr=[r for r in finals if r['sport']==s];fo=[r for r in o['predictions'] if r['sport']==s];ints=[r for r in o['intelligence']['predictions'] if r['sport']==s]
 def allfields(r,fields):return all(r.get(side+'_stats',{}).get(f) is not None for side in ('home','away') for f in fields)
 coverage[s]={'current_rows':len(ex),'both_form_rest':sum(allfields(r,['last_5_win_pct','last_10_win_pct','hours_since_last_start']) for r in ex),'both_form_rest_and_venue':sum(allfields(r,['last_5_win_pct','last_10_win_pct','hours_since_last_start','home_win_pct','away_win_pct']) for r in ex),'historical_final_rows':len(fr),'missing_final_ids':sum(not(r.get('home_id') and r.get('away_id')) for r in fr),'winner_forecasts':sum(r['status']=='RESEARCH_FORECAST' for r in fo),'unavailable':sum(r['status']!='RESEARCH_FORECAST' for r in fo),'model_version_counts':dict(collections.Counter(r['model_version'] for r in fo)),'estimator_counts':dict(collections.Counter(r['model'] for r in fo)),'schedule_verified':sum(r['validation'].get('schedule_verified') is True for r in ints),'summary_verified':sum(r['validation'].get('summary_verified') is True for r in ints),'injury_report_groups_available':sum(bool(r['validation'].get('injury_report_groups')) for r in ints),'validated_historical_advanced_replay_rows':None}
task={'05.01':'BLOCKED original frozen artifact not recovered; existence elsewhere unknown','05.02':'BLOCKED original bundle SHA unknown; cache version is not byte SHA','05.03':'BLOCKED original and replacement training-data cutoff unverified','05.04':'BLOCKED original bundle unavailable; Dec28 replacement restores only in backend, byte access unavailable to this role','05.05':'BLOCKED original/exact replacement; separate research test suites passed','05.06':'BLOCKED exact original/replacement replay; separate fixed-form retrospective and receipt-published diagnostic executed','05.07':'BLOCKED strict timestamped walk-forward inputs for original frozen model missing','05.08':'BLOCKED original training/feature lineage and leakage certification; independent receipt/time/identity controls exercised in separate diagnostics','05.09':'PARTIAL 109 unchanged replacement log-only pairs plus no-fit research metrics; official null','05.10':'PARTIAL local independently executed handoff ready; remote versioned append/readback by coordinator pending'}
r={'date':'2027-01-01','report_version':'1.0','role':'05','assignment':'Original frozen Challenger recovery and eligible replay only; separate authorized no-fit research','status':'BLOCKED_ORIGINAL','pinned_main':pins['main'],'inputs':pins['files'],'model':'adaptive_v4_shadow_1','challenger_bundle_sha256':None,'training_cutoff_utc':None,'strict_paired_games':0,'strict_score':None,'metrics':{k:None for k in ('log_loss','brier','roi','accuracy','calibration','drawdown')},'repository_access':{'inventory':'Scoped public GET succeeded','cache_metadata_accessible':True,'original_bundle_bytes_accessible':False,'original_bundle_exists':'UNKNOWN','original_cutoff_verified':False,'replacement_bundle_bytes_accessible':False,'replacement_is_dec28_Torch_training':True},'actions_inventory':inv,'backend':{'original_frozen_verified':False,'shadow':latest,'cumulative_snapshots':snapshots,'replacement_trained_utc':'2026-12-28T05:13:03.955842Z','replacement_expired_utc':'2026-12-30T05:13:03.955842Z','replacement_stale_at_latest':True,'replacement_model_sha256':None,'replacement_training_cutoff_utc':None,'replacement_offline_replayed':False,'production_selected':latest['production_selected'],'latest_receipt':receipt,'receipt_proof':sources[-2:],'live_model_counts':{'v1.6_raw':sum(v['winner_forecasts'] for v in coverage.values())},'live_sport_counts':{k:v['winner_forecasts'] for k,v in coverage.items()}},'separate_research':{'fixed_form':fixed,'prospective_v1':{k:pv[k] for k in ['graded_count','pending_count','excluded_count','paired_count','metrics','by_sport','source_sha256']},'legacy_v2':{k:legacy[k] for k in ['graded_count','pending_count','excluded_count','paired_count','metrics','by_sport','source_sha256','excluded','pending']},'matchup':{k:match[k] for k in ['scope','warning','fixed_weights','source_finals','rejected','sports','input_sha256']},'receipt_fixed_form':{k:v for k,v in rf.items() if k!='records'},'coverage':coverage,'current_snapshots_not_historical_proof':True,'sport_specific_timed_advanced_inputs_for_strict_replay_verified':False},'test_counts':{'fixed_form':25,'capture_grade':15,'matchup':7,'receipt_fixed_form':6,'total_passed':53,'failures':0},'gate':load('gate_output.json'),'gate_exit':int((P/'gate_exit.txt').read_text()),'gate_warning':'prior_report_consistent false is 109 older log-only replacement pairs versus zero original strict pairs. Recovered/ paths are explicitly absent; no real private ledger accessed.','evidence_sha256':hashes,'task_status':task,'promotion_recommendation':'KEEP_CHAMPION; strict evidence absent; no stale replacement trial; only fresh verified distinct NBA/NHL TRACK_ONLY research package under owner authorization','blockers_eta':'Artifact/cutoff/time lineage availability unknown, no date promised. Once truly frozen bytes and source cutoff accessible, verify and run eligible replay next authorized window.'}
dump('challenger_report_v1.0.json',r)
def metric(v):
    if not v.get('n',v.get('samples',0)):return 'n=0 / null'
    return f"{100*v['accuracy']:.2f}% / {v['brier']:.6f} / {v['log_loss']:.6f}"
def mece(v):return metric(v)+f" / ECE {v['ece_10']:.6f}"
lines=['# Agent 05 independent Challenger report — 2027-01-01 v1.0','Assignment: original frozen Challenger read-only recovery and eligible replay; separate authorized fixed-form, legacy, receipt-published and NBA/NHL no-fit diagnostics. No training, deploy, wager, paid call, production or private-ledger changes. Pinned main '+pins['main']+'; verified all four Git blob and SHA256 digests.']
lines += [f"- {x['path']}: blob {x['blob']}; SHA256 {x['sha256']}; {x['bytes']} bytes" for x in pins['files']]
lines += ['','## Original frozen model: BLOCKED','Public scoped cache/artifact/release inventory GETs all HTTP200. No authentic original artifact/hash/cutoff accessible; existence elsewhere unknown (not proof of absence worldwide). No new package observed, only Dec28 trained cache and audit archive. Cache version is not a package byte digest. Gate exits 2; strict paired rows 0, all six metrics null (25% log loss, 20% Brier, 20% ROI, 15% accuracy, 10% calibration, 10% drawdown). No weighted score, promotion or retraining. Dec31 historical 109 are replacement log-only rows not original. No private ledger reads. Only paths explicitly absent under local recovered/ provided to gate.',
'Fresh V4 run52969521875, window job164001775954: '+windowlog+'; train and verify skipped. No historical workflow sweep.',
'Only previous Dec28 cache12849107581 omniquant-v4-trained-2026-12-28 and audit cache12849075850 found; latest last-access timestamps '+inv['v4_cache'][0]['last_accessed_at']+' and '+inv['audit_cache'][0]['last_accessed_at']+'. Artifact 18023023077 scorecard only, no release. Read-only scoped GET succeeds; bundle contents remain inaccessible.','',
'## Distinct replacement: stale Dec28 package, logged evidence only','Prior verified run52229515327/job161514448137 reported actual Dec28 training 05:13:03.955842Z with Torch; training counts NBA483, NHL623, NFL228, NCAAF92, NCAAB1774. Source adaptive_v4.py unchanged SHA256 927fb87fc8baf931a27457c5dc86b79f3e089a1e6a4f01fd1cf2935696a4d99f MAX_AGE 48h; expired Dec30 05:13:03.955842Z. No verified byte SHA or exact training-data cutoff for this distinct replacement. Dec28 audits NBA170/NHL181 were retrospective candidates, not exact restored package. No exact offline out-of-training scoring possible. Restore does not renew validity.']
lines += [f"- run {v['run_id']} / job {v['job_id']} @ {v['generated_utc']}: {v['ledger_rows']} ledger rows, {v['paired']} cumulative log pairs, {v['production_selected']} V4 selected." for v in snapshots]
lines += ['','|Sport|Log pair count|Champion acc/Brier/LL|Dec28 replacement acc/Brier/LL|','|---|---:|---|---|']
for s in sports:
 v=latest['sports'][s];c=v['cohorts'][0];lines.append(f"|{s}|{v['paired']}|{metric(c['champion'])}|{metric(c['challenger'])}|")
lines += ['','All 109 logged pairs/metrics unchanged vs Dec31; CIs null, calibrated n=0, KEEP_CHAMPION. NBA/NHL worse in all three metrics. No pooling across sports or cumulative snapshots. No strict ROI/drawdown or statistical superiority. No separate owner-trial activation observed: run_backend.py routes only reviewed promotion path if file exists and freshness/gates pass. Pinned tree lacks v4_promotion.json and dedicated trial route; 0 V4 selections. Current public export '+str(sum(v['winner_forecasts'] for v in coverage.values()))+' forecasts all v1.6_raw TRACK_ONLY; '+str(sum(v['unavailable'] for v in coverage.values()))+' unavailable rows. Owner NBA/NHL separate TRACK_ONLY trial requires exact verified fresh package; no NFL/college change.','Latest durable publication proof: '+jobproof]
lines += [f"- {v['path']}: blob {v['blob']}; SHA256 {v['sha256']}" for v in sources[-2:]]
lines += ['','## Separate fixed-form no-fit retrospective replay — 25 tests passed; byte-identical repeat','Already-authorized immutable challenger_form_fixed_v1, not original V4; no training, odds/ROI/drawdown or promotion. Original and observed-lock cohorts overlap; do not sum. Observed timestamp is not necessarily published pregame; separate strict receipt-published diagnostic below.']
for k in ('original','locked'):
 c=fixed['report']['cohorts'][k]['overall'];old=prior['separate_research']['fixed_form']['report']['cohorts'][k]['overall']['champion']['n']
 lines.append(f"- {k}: {c['champion']['n']} rows (+{c['champion']['n']-old} vs Dec31), UTC days {c['utc_days']}; aggregate preserved in diagnostic JSON, no cross-sport model or promotion inferred.")
lines += ['','|Sport|Observed-lock n|Champion acc/Brier/LL|Fixed form acc/Brier/LL|Original n|','|---|---:|---|---|---:|']
for s in sports:
 a=fixed['report']['cohorts']['locked']['by_sport'][s];b=fixed['report']['cohorts']['original']['by_sport'][s]
 lines.append(f"|{s}|{a['champion']['n']}|{metric(a['champion'])}|{metric(a['challenger'])}|{b['champion']['n']}|")
lines += ['','NBA observed lock higher accuracy and lower Brier/LL; NBA original cohort lower accuracy, do not extrapolate. NHL inferior on observed and original; NFL accuracy only better observed but both losses worse. Ties half in fixed-form scoring. Separate per-sport diagnostics, no universal weight or new model.','',
'## Independent first-receipt fixed-form replay — 6 new tests passed','Published first eligible forecast and later final from exact successful archive receipt proof. Hash-verified common ingestion only; independent standard-library immutable fixed-form scoring on recorded win-rate/counts. Provider original source features not fully certified; not official model competition. 24h embargo for prior H2H labels; no fit. Current per-sport advanced inputs not verified. Day-cluster bootstrap descriptive only (fixed form minus Champion; 2,000 draws).']
lines += [f"- {rf['archive_counts']['verified_pairs']} verified archive receipts, matched labels {rf['archive_counts']['matched_labels']}, replayed {rf['actual_replay_n']}, exclusions {rf['excluded']}; source manifest SHA {rf['manifest_sha256']}, ingestion source {rf['ingestion_source_sha256']}."]
lines += ['','|Sport|n|Champion acc/Brier/LL|Fixed form acc/Brier/LL|95% day-bootstrap accuracy delta|','|---|---:|---|---|---|']
for s in sports:
 z=rf['sports'][s];a=z['comparison'];ci=z['day_bootstrap_ci95_fixed_minus_champion']; deltas='null' if not ci else ' to '.join(f'{100*v:+.2f}pp' for v in ci['accuracy_delta'])
 lines.append(f"|{s}|{a['champion']['n']}|{metric(a['champion'])}|{metric(a['challenger'])}|{deltas}|")
lines += ['','Directional feature coverage separately by league; sign is not a probability and no Brier/LL is invented for the signs. Baseline losses and accuracy by same non-tied feature subset are in receipt_fixed_form_v1.0.json. H2H shrinkage uses minimum three prior verified finals 24h embargo and no sport mixing; no new weighting.']
lines += ['','|Sport|Published n|Exact expanded context|H2H any/min3|last5 sign correct/n (Champion %)|last10 sign correct/n (Champion %)|rest sign correct/n (Champion %)|','|---|---:|---:|---:|---|---|---|']
for s in sports:
 z=rf['sports'][s]
 def dm(k):
  x=z['direction_signs'].get(k);return 'n/a' if not x or not x['non_tied'] else f"{x['direction_correct']}/{x['non_tied']} ({100*x['same_games_champion']['accuracy']:.1f}%)"
 lines.append(f"|{s}|{z['comparison']['champion']['n']}|{z['expanded_receipt_matched']}|{z['h2h_any']}/{z['h2h_min3']}|{dm('last5')}|{dm('last10')}|{dm('rest_hours')}|")
lines += ['','Historical advanced feature audit:']
for s in sports:lines.append(f"- {s}: unverified and excluded, no new weight: "+', '.join(rf['sports'][s]['unverified_advanced_groups']))
lines += ['','## Separate prospective v1 and legacy v2 capture grading — 15 tests passed','V1 immutable two-event capture both graded unchanged (NBA miss, NHL win); Champion and form 50% each, form worse Brier .370114 vs .269944 and LL .949523 vs .734091. Legacy v2 137 graded unchanged, 1 pending NCAAB 401922289, 2 excluded NCAAB 401911067/401921196 ambiguous/changed identity. Accuracy 71.53%, four ties half, Brier .193792 LL .564534 ECE .169100; no paired Champion/market or proven v2 source. No pooling overlapping captures, no private ledger, no source-capture bytes republished.']
lines += ['','|Sport|Legacy graded|Accuracy|','|---|---:|---:|']
for s in sports:
 c=legacy['by_sport'][s]['challenger'];lines.append(f"|{s}|{c['n']}|{100*c['accuracy']:.2f}%|")
lines += ['','## Current five-sport feature coverage and no-fit retrospective H2H/recency proxy — 7 tests passed','Current snapshots not historical pregame proof. Rest start-to-start gap not confirmed recovery; venue/form present ≠ verified lineup/goalie. No name guessing.']
lines += ['','|Sport|Current rows|Form/rest both|Form/rest/venue both|Missing final IDs|Summary / injury groups|','|---|---:|---:|---:|---:|---:|']
for s in sports:
 z=coverage[s];lines.append(f"|{s}|{z['current_rows']}|{z['both_form_rest']}|{z['both_form_rest_and_venue']}|{z['missing_final_ids']}/{z['historical_final_rows']}|{z['summary_verified']}/{z['injury_report_groups_available']}|")
lines += ['','Original previously saved H2H/recency proxy weights (20% form,10% H2H) illustrative only and unchanged; final-start proxy 24h, NOT source timestamp proof. No new weights proposed.']
for s in ('NBA','NHL'):
 z=match['sports'][s];a=z['all']; rs=[v for v in match['rows'] if v['sport']==s]; changes={k:sum((x['p'][k]>.5)!=(x['p']['champion']>.5) for x in rs) for k in ('form20','h2h10','both')}
 lines.append(f"- {s}: paired {a['champion']['n']}; form {z['recent_form_available']['champion']['n']}; H2H {z['h2h_available']['champion']['n']}; Champion {metric(a['champion'])}; form {metric(a['form20'])}; H2H {metric(a['h2h10'])}; both {metric(a['both'])}; changed calls {changes}; no evidence of sustained superiority.")
lines += ['','## Actual commands and hashes — 53 tests passed','Scoped fetches (GET only), successful log connector verification, regression executable and independent receipt research.']
lines += ['    python fetch_inventory.py','    python fetch_fresh_jobs.py','    python verify_pins_and_sources.py','    ./execute_diagnostics.sh  # contains exact pinned hash CLI, 25+15+7 tests, compare repeat, gate exit2','    python receipt_fixed_form.py --self-test',f"    python receipt_fixed_form.py --manifest ../agent06/feedback_manifest_2027-01-01.json --manifest-sha256 {rf['manifest_sha256']} --cache ../agent06/archive_cache --as-of {rf['as_of']} --output receipt_fixed_form_v1.0.json",'    python build_role05_report.py','', 'No historical re-sweep; only three fresh backend logs and one fresh V4 window job. Exact code/input/output SHA256:']
lines += [f"- {f}: {v}" for f,v in hashes.items()]
lines += ['','## Punch-out IDs / Agent08 handoff']+[f"- {k}: {v}" for k,v in task.items()]
lines += ['','Actionable blocker: original frozen package bytes and immutable source/cutoff metadata must first be delivered/recovered, plus timestamped historical features and matching odds/settlement. Availability ETA unknown; hash verification and eligible replay next authorized session upon access. New replacement bytes and fresh verified package also unavailable; no exact out-of-training test, no stale trial routing. For advanced metrics verify time and identity of actual sport-specific sources, then independently test same-game league models and ablation; not estimated values or guessed player/goaltender availability. Do not infer completed register counts from historical labels. Keep Champion and historical artifacts unchanged. Report publication/readback owned by coordinator.']
(P/'challenger_report_v1.0.md').write_text('\n'.join(lines)+'\n')
print('READY',sha(P/'challenger_report_v1.0.json'),sha(P/'challenger_report_v1.0.md'))
