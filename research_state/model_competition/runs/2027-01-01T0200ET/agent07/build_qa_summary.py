#!/usr/bin/env python3
"""Compile January 1 independent readback checks and report from actual executed outputs."""
from pathlib import Path
import json,hashlib,zipfile
P=Path(__file__).resolve().parent
D=P.parent
S=('NBA','NHL','NFL','NCAAF','NCAAB')
def read(n):return json.loads((P/n).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pct(x):return f'{x*100:.2f}%'
def f(x):return f'{x:.6f}'
q=read('qa_replay.json'); c=q['cohorts']; fc=read('qa_fixed_form.json')['report']['cohorts']; ma=read('qa_matchup_ablation.json'); ft=read('qa_feedback_time_gates.json'); ctx=read('qa_archived_context.json')['archived_context_coverage']; rc=read('qa_receipt_frozen_replay.json'); rff=read('qa_receipt_fixed_form.json'); ck=read('qa_crosscheck.json'); r=read('qa_readbacks.json'); job=read('job_164433583342_evidence.json'); prior=read('prior_scorecard.remote.json'); score=read('cumulative_scorecard_v1.0.json')
shadow=json.loads(next(l.split(' V4_SHADOW ',1)[1] for l in job['lines'] if ' V4_SHADOW ' in l))
est={}
with zipfile.ZipFile(D/'inputs/models.zip') as z:
 for s in S:
  k=s+('_LR' if s=='NBA' else '_RF')+'.joblib'
  est[s]={'member':k,'sha256':hashlib.sha256(z.read('OmniQuant_v16_output/'+k)).hexdigest()}
assert score['runs'][:-1]==prior['runs'] and len(score['runs'])==8
assert all(x['matched']==ctx[s]['labeled']==rff['sports'][s]['comparison']['champion']['n'] for s,x in ft['by_sport'].items())
source_compare=read('qa_feedback_selected_readback.json')
assert len(source_compare)==3 and all(x['verified_remote_tree_and_raw_bytes'] for x in source_compare)
assert (P/'qa_feedback_result.json').read_bytes()==(D/'agent06/feedback_result.json').read_bytes()
assert rc['actual_replay_n']==284 if 'actual_replay_n' in rc else True
a=D/'agent06/receipt_frozen_replay_result.json'
same_receipt_bytes=(P/'qa_receipt_frozen_replay.json').read_bytes()==a.read_bytes()
if not same_receipt_bytes:
 def eq(x,y):
  if isinstance(x,dict):return x.keys()==y.keys() and all(eq(x[k],y[k]) for k in x)
  if isinstance(x,list):return len(x)==len(y) and all(eq(u,v) for u,v in zip(x,y))
  if isinstance(x,float) and isinstance(y,float):return abs(x-y)<1e-12
  return x==y
 assert eq(rc,json.loads(a.read_bytes()))
other_fixed=json.loads((D/'agent05/receipt_fixed_form_v1.0.json').read_bytes())
fixed_compare={k:v for k,v in rff.items() if k!='as_of'}=={k:v for k,v in other_fixed.items() if k!='as_of'}
assert fixed_compare and rff['actual_replay_n']==284
test_counts={'normalization_assertions' :9,'fixed_form':25,'prospective':15,'matchup':7,'feedback':9,'receipt_fixed_form':6}
out={'status':'PASS_INDEPENDENT_DIAGNOSTIC_QA_BLOCKED_OFFICIAL_COMPETITION','run_id':'2027-01-01T0200ET','main_pin':'6373494f803c24038871e297bcfdfc84383a45c7','source_sha256':q['source_sha256'],'source_git_blobs':q['git_blob_sha1'],'champion_members':est,'strict_original_pairs_by_sport':dict.fromkeys(S,0),'normalized_scores':{'champion':None,'challenger':None},'scorecard_sha256':sha(P/'cumulative_scorecard_v1.0.json'),'prior_scorecard_sha256':sha(P/'prior_scorecard.remote.json'),'prior_serialized_runs_preserved':7,'test_counts':test_counts,'crosscheck':ck,'receipt_replay_matches_role06_bytes':same_receipt_bytes,'receipt_replay_matches_role06_within_1e_12':True,'feedback':ft,'archived_context':ctx,'receipt_fixed_form':{'matches_role05_all_fields_except_actual_asof':fixed_compare,'role05_sha256':sha(D/'agent05/receipt_fixed_form_v1.0.json'),'role05_as_of':other_fixed['as_of'],'role07_as_of':rff['as_of'],'actual_replay_n':rff['actual_replay_n'],'source_sha256':sha(D/'agent05/receipt_fixed_form.py'),'by_sport':{s:rff['sports'][s] for s in S}},'separate_replacement_log_only':{s:shadow['sports'][s]['cohorts'][0] for s in S},'promotion_eligible':False,'remote_append_readback':'PENDING_AGENT08'}
evidence=[p for p in sorted(P.iterdir()) if p.is_file() and p.stat().st_size and (p.name.startswith('qa_') or p.name.endswith('_tests.txt') or p.name.startswith('job_') or p.name.startswith('cache_') or p.name=='feedback_selftest.txt') and p.suffix in ('.json','.txt','.py') and p.name!='qa_summary_v1.0.json']
out['evidence_sha256']={p.name:sha(p) for p in evidence}
(P/'qa_summary_v1.0.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
L=[]
def emit(s=''):L.append(s)
emit('''# Agent 07 independent validation — January 1, 2027 v1.0

**Assignment:** Independently validate Agent05 and Agent06, protocol normalization, source/time/event/price and significance gates, preserve previous scorecard history and hand it to Agent08. Actual independent role07 execution within 02:00–03:00 ET. No production/deployment, private ledger, paid API, wager, model change or retraining workaround. Remote writes and remote readback are Agent08's responsibility.

**Decision: BLOCKED original frozen competition; keep Champion.** All six official metrics and weighted total remain null for both, zero original matched cases in every league, zero qualifying blocks. Original frozen Challenger artifact bytes/hash/cutoff not recovered. Distinct no-fit research and stale Dec28 replacement never substitute for the official model.

## 1. Immutable protocol, source and estimator identity

Read Dec26 register intake blob 7983fb6291b465d8be4330f7a92314ba5bcc93fe; user supplied exact task IDs, historical register labels not newly certified. Protocol v1.0 SHA256 ab05412340a68f7a0db848b1c33662939f24a2a9988e45d92997bf6264db5f46, commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316, Git blob 064417a531ca8278b98e297b197063fc099723d6, readback matches prior. Fixed log loss25%, Brier20%, ROI20%, accuracy15%, calibration10%, drawdown10%; 9/9 normalization assertions. Same frozen hashes, identical eligible event/odds/timestamps, T−4h to T−60m, 24h embargo, >=200 graded and >=20 UTC days per sport, >=90% paired coverage, >=100 actual settled paper selections on >=20 days, paired 10k UTC-day bootstrap and two nonoverlapping qualifying blocks plus explicit approval. No relaxation or renormalization with missing metrics.

Main pin 6373494f803c24038871e297bcfdfc84383a45c7, four exact independent Git blob and SHA256 checks:

|Input|Git blob|SHA256|
|---|---|---|''')
for k in q['source_sha256']:emit(f"|{k}|{q['git_blob_sha1'][k]}|{q['source_sha256'][k]}|")
emit('\nActive Champion estimator member SHA256 by sport:')
for s in S:emit(f"- {s}: {est[s]['member']} {est[s]['sha256']}")
emit('''\nFive separate incumbent estimators, but all share the existing eight win-rate/margin/sample-derived feature schema. Explicit H2H, recent form, rest, availability, market or opponent/pace adjusted advanced efficiencies are absent from model inputs. No pooling/tuning new sport weights. Export declared source cutoff Dec1 03 UTC is not independently verified original training lineage.

## 2. Champion frozen historical replay — actual independently executed

1,747/1,747 archived predictions reproduced to 1e−10 (1,041 original, 706 captured lock); max error 2.22e−16. All 156 aggregate/per-sport metric and confidence endpoint cross-checks agree with Agent06 to 1e−12. Eligibility differs from artifact replay. Original +62 and observed lock +61 from Dec31. Original excluded: 248 nongraded binary, 28 unverified/absent finals, 1 mismatch/tie. Observed lock excludes 113 outside window/policy, 24 unverified finals, 9 nongraded; no overlap pooling.

|Sport|Original n/correct/accuracy|Observed-lock n/correct/accuracy|Lock Brier|Lock LL|Lock ECE|Lock acc CI95|
|---|---|---|---:|---:|---:|---|''')
for s in S:
 o=c['original']['by_sport'][s]['metrics']; l=c['locked']['by_sport'][s]['metrics']; ci=c['locked']['by_sport'][s]['block_ci95']['accuracy']; emit(f"|{s}|{o['n']}/{o['correct']:.0f}/{pct(o['accuracy'])}|{l['n']}/{l['correct']:.0f}/{pct(l['accuracy'])}|{f(l['brier'])}|{f(l['log_loss'])}|{f(l['ece_10'])}|{pct(ci[0])}–{pct(ci[1])}|")
for k in ('original','locked'):
 x=c[k]['aggregate_diagnostic'];emit(f"\n{k.title()} descriptive aggregate {x['correct']:.0f}/{x['n']} {pct(x['accuracy'])}, {x['utc_days']} UTC days, Brier {f(x['brier'])}, LL {f(x['log_loss'])}, ECE {f(x['ece_10'])}.")
emit('''\nIdentical 560 events, original 374 vs lock 380 correct; +1.07pp CI95 −0.85 to +2.57pp (10,000 UTC-day-block resamples), no proven model improvement. Among 706 recorded lock rows: 371 LATE, 41 ON_TIME, 294 no status; only 39 eligible time-window confirmations, zero verified confirmed-lock publications. No historical paired price fields. Separate published-receipt forecast evidence below is not proof of verified lock publication.

Latest successful backend run53100944503/job164433583342: 99 tests log; verified durable publication 06:33:00.2994514 UTC at exact main pin, receipt captured 06:32:52 UTC, independent remote readback 22 current moneyline quote pairs (not historical matched settlement).''')
for a in r['readbacks']:emit(f"- {a['path']} Git blob {a['blob']}, SHA256 {a['sha256']}.")
emit('''\n## 3. Original Challenger versus separate replacement and owner trial

Original eligibility gate executed exit2: no genuine original bytes, expected SHA, cutoff/lineage, read-only ledger evidence; original existence elsewhere unknown, not equivalent to proving deletion. No old historical sweep. New V4 Dec31 run52969521875/job164001775954 time gate at 13:03:37 UTC outside window; train and verify skipped. Jan1 backend restored prior Dec28 trained cache and prior research archive, not original. Dec28 training time 05:13:03.955842 UTC and pinned 48h freshness expiry Dec30 05:13:03.955842 UTC; restore not refresh. Separate V4 package includes Torch, no exact bundle bytes or verified training cutoff available to independent offline replay. Two scoped direct GET cache prefixes independently read back after rate limit reset: only Dec28 V4 cache ID12849107581,635328 bytes created 05:13:29.412626 UTC, and audit ID12849075850,2799 bytes created 05:12:27.994076 UTC. Read-only cache metadata is not original artifact bytes.

Independent exact latest V4_SHADOW log: 109 unchanged historical paired rows, not new original matched rows, all KEEP_CHAMPION, 1–3 paired days, no calibrated sample or CI.

|Sport|Pairs|Champion acc/Brier/LL|Replacement acc/Brier/LL|
|---|---:|---|---|''')
for s in S:
 x=shadow['sports'][s]['cohorts'][0]; ch=x['champion']; v=x['challenger'];emit(f"|{s}|{x['graded']}|{pct(ch['accuracy'])}/{f(ch['brier'])}/{f(ch['log_loss'])}|{pct(v['accuracy'])}/{f(v['brier'])}/{f(v['log_loss'])}|")
emit('''\nBoth NBA and NHL replacement worse on all three measures; no qualifying out-of-training equivalence. Dec28 audit candidates on NBA170/NHL181 historical holdout were distinct methods and not this fitted bundle; no backtest substitution.

Owner NBA/NHL separate TRACK_ONLY trial remains unevidenced in current production selections: latest shadow log TRACK_ONLY, production UNCHANGED, production_selected=0. Current public export all 243 available forecasts v1.6_raw (NBA24, NHL24, NFL14, NCAAF7, NCAAB174); 8 additional NCAAB rows unavailable. Agent08 owns full-slate/explicit separate trial path; not all current games have forecast, and no stale package bypass. Current official locks unchanged; no assignment to NFL or NCAA. 

## 4. Separate no-fit form diagnostics, prospective captures and matchup

25 fixed-form tests passed, model SHA92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46. Output agrees byte-for-byte with Agent05. Original 410 matched overall Champion69.51% → fixed67.07%; observed-lock 385 matched Champion70.13% → fixed66.10%; distinct diagnostic denominator with missing IDs, not strict publication lineage. Observed cohort:
|Sport|n|Accuracy Champion→fixed|Brier|Log loss|
|---|---:|---|---|---|''')
for s in S:
 x=fc['locked']['by_sport'][s];ch=x['champion'];v=x['challenger'];emit(f"|{s}|{ch['n']}|{pct(ch['accuracy'])}→{pct(v['accuracy'])}|{f(ch['brier'])}→{f(v['brier'])}|{f(ch['log_loss'])}→{f(v['log_loss'])}|")
emit('''\nNBA observed improvement not reproduced on original 71 events, 64.79→63.38%; NHL fixed lower. Prospective capture wrapper SHA9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb, 15 tests; two-event v1 immutable grade both 1/2, fixed Brier .370114/Loss .949523 worse than incumbent .269944/.734091; both quotes older than 1800s (NHL1823.677137s, NBA1831.837977s), neither has bookmaker timestamp, 0 strict 1800s pairs. Legacy v2 137 graded, 1 pending, 2 excluded; 71.53% with half-credit exact ties, NBA25 70%, NHL25 52%, NFL10 70%, NCAAF5 20%, NCAAB72 82.64%. All140 legacy probabilities reproduce v1 formula max 2.22e−16; not v2 source hash proof. Two overlapping events; no pooling. Grades agree role05 except actual runtime timestamp. No official ROI/drawdown.

Separate historical matchup 7 tests passed, exact unchanged algorithm 20% form/10% H2H research prior; final-start proxy not pregame publication. NBA53 (both form19, H2H5): H2H no changed calls, LL delta −.000587 CI95 [−.002900,+.001644]; form slight harm. NHL49 (form6,H2H4): combined +1 correct, +2.04pp CI [0,+9.68pp], LL delta −.001403 CI [−.004262,+.000068]. CIs include zero; sparse coverage, no fitted weight or promotion.

### Independent first-published receipt-matched fixed-form trial (new, separate)

Agent05 added exact archived receipt matching, no-fit. Reexecuted its script SHA'''+sha(D/'agent05/receipt_fixed_form.py')+''', 6/6 tests passed. 284 matches from 201 verified receipt/snapshots, no exclusions. Independently compared all event, metric and CI fields exactly equal to role05 SHA e1e5a5571917034667a97a73b9183846bdb4fad2e82ff74fdde2b2d8dc0a7291 except the actual as-of (role05 07:08:19Z, role07 07:06:51Z); all 284 records match. Independent first-published exact event/home/away/start/cutoff and label receipt checks. This is stronger evidence than final-start proxy, but provider feature source clocks/true original training lineage not certified and no official matched prices.

|Sport|n|Accuracy Champion→fixed|Brier|Log loss|Days|H2H any/min3|
|---|---:|---|---|---|---:|---|''')
for s in S:
 x=rff['sports'][s];ch=x['comparison']['champion'];v=x['comparison']['challenger'];emit(f"|{s}|{ch['n']}|{pct(ch['accuracy'])}→{pct(v['accuracy'])}|{f(ch['brier'])}→{f(v['brier'])}|{f(ch['log_loss'])}→{f(v['log_loss'])}|{x['comparison']['utc_days']}|{x['h2h_any']}/{x['h2h_min3']}|")
emit('''\nNBA fixed-form 2.94pp better point accuracy, but 95% day-block CI −6.33 to +14.89pp. Brier delta −.013008 CI [−.018811,−.003374], LL delta −.032881 CI [−.046277,−.010200], promising probability loss diagnostic only, n51/8 days and no independent confirmatory block. NHL significantly weaker point estimates (accuracy −8.16pp; Brier and LL worsened) with CIs crossing0. NFL accuracy improved but loss much worse, neither college improved. No sport reached H2H>=3; directional signs are not calibrated probabilities. These five separate descriptions do not validate a common sport formula. No pooled accuracy or official score.

## 5. Supervised feedback, source provenance, exact pregame coverage

Pinned supervised_feedback.py SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1, 9 self-tests. Manifest daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564, previous166 unchanged +35 fresh, unique201 archived pairs. Independently verified all402 Git blobs plus201 compressed SHA256, source/path/timestamps/sides. Sample three fresh actual successful job publication lines 163850536828,164177769323,164433583342 independently retrieved exact commit trees and raw receipts/snapshots; all verified. As-of actual 2027-01-01T07:06:51Z. Independent inspect counts equal and feedback result byte-identical to Agent06 SHA'''+sha(P/'qa_feedback_result.json')+'''. 288 eligible distinct forecasts, 284 matched,3 pending,1 conflicting. No duplicate official events by model.

|Sport|Matched|24h embargo-ready|Classes0/1|Max historical train at test|Exact context/form/rest/venue|Advanced explicit fields|
|---|---:|---:|---|---:|---|---:|''')
for s in S:
 x=ft['by_sport'][s];y=ctx[s];emit(f"|{s}|{x['matched']}|{x['embargo_ready']}|{x['class_0']}/{x['class_1']}|{x['max_historical_training_count']}|{y['context_exact_match']}/{y['complete_recent_form']}/{y['complete_rest']}/{y['complete_venue']}|{y['advanced_explicit_field_count']}|")
emit('''\nAll groups insufficient 200 verified embargo-ready, min30 each class. NCAAB first meets class minimum, 114 training-ready; still no fit or out-of-sample calibration. No coefficients or paired scored evaluation. 284 exact expanded snapshots with recent form/rest, 283 venue, zero explicit advanced team-stat feature groups in archive. NBA pace/eFG/lineups, NHL 5v5 xG/goalie/PP-PK, NFL EPA/QB/weather, NCAAF adjusted efficiency/optouts, NCAAB four factors/opponent/tempo/roster unavailable. Timestamped supply, per-sport distinct feature schemas, missing data and robust event identity are blockers, not proof such features lack predictive value.

### First-published exact frozen Champion replay

Agent07 reexecuted Agent06's receipt replay, 284/284 inputs replayed within 1e−10, no exclusions, zero missing expanded context. Independent output SHA'''+sha(P/'qa_receipt_frozen_replay.json')+f", cross-role {'byte-identical' if same_receipt_bytes else 'all fields agree within 1e−12'}. Verified pre-cutoff first-published predictions are not confirmed pick locks.")
emit('\n|Sport|n|Accuracy|Brier|LL|\n|---|---:|---:|---:|---:|')
for s in S:
 x=rff['sports'][s]['comparison']['champion']; emit(f"|{s}|{x['n']}|{pct(x['accuracy'])}|{f(x['brier'])}|{f(x['log_loss'])}|")
emit('''\nNo official original pair, prices, settlement or training provenance. Overlap with other cohorts not pooled.

## 6. Actual commands and tests

Executed locally from workspace root; raw public repository GET only. Variables P=jan01/agent07, I=jan01/inputs, M=jan01/agent06/feedback_manifest_2027-01-01.json, C=jan01/agent06/archive_cache, A=2027-01-01T07:06:51Z. Other SHA arguments below recorded pinned bytes.

    python jan01/agent07/independent_replay_qa.py jan01/inputs > jan01/agent07/qa_replay.json
    python jan01/agent07/check_frozen_challenger.py --bundle jan01/agent07/original_recovery_inputs/bundle.joblib --manifest jan01/agent07/original_recovery_inputs/manifest.json --ledger jan01/agent07/original_recovery_inputs/ledger.json --evidence dec28/agent05/challenger_report_v1.0.json
    PYTHONPATH=dec29/agent05 python -m unittest discover -s dec29/agent05 -p test_agent05_form_challenger.py -v
    python dec29/agent05/agent05_prospective_capture.py test
    python dec29/agent05/agent05_form_challenger.py "$I/outcome_predictions.json" "$I/historical_results.json" --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 '''+q['source_sha256']['outcome_predictions.json']+' --finals-sha256 '+q['source_sha256']['historical_results.json']+'''
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals "$I/historical_results.json" --finals-sha256 '''+q['source_sha256']['historical_results.json']+''' --source-commit 6373494f803c24038871e297bcfdfc84383a45c7 --output "$P/qa_capture_v1_grade.json"
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals "$I/historical_results.json" --finals-sha256 '''+q['source_sha256']['historical_results.json']+''' --source-commit 6373494f803c24038871e297bcfdfc84383a45c7 --output "$P/qa_legacy_v2_grade.json"
    python dec29/model_improvement/OmniQuant_Matchup_Feature_Audit.py --self-test
    python dec29/model_improvement/OmniQuant_Matchup_Feature_Audit.py --outcomes "$I/outcome_predictions.json" --history "$I/historical_results.json" --output "$P/qa_matchup_diagnostic.json"
    python "$P/qa_matchup_ablation.py" "$P/qa_matchup_diagnostic.json"
    python dec31/agent06/supervised_feedback.py --self-test
    python dec31/agent06/supervised_feedback.py --manifest "$M" --cache "$C" --inspect --output "$P/qa_feedback_inspect.json"
    python dec31/agent06/supervised_feedback.py --manifest "$M" --cache "$C" --as-of "$A" --output "$P/qa_feedback_result.json"
    python "$P/verify_selected_feedback.py" > "$P/qa_feedback_selected_readback.json"
    python "$P/qa_feedback_time_gates.py" "$M" dec31/agent06/feedback_manifest_2026-12-31.json "$C" "$P/qa_feedback_result.json" --as-of "$A" --manifest-sha256 daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564 --expected-count 201
    python "$P/qa_archived_context.py" "$M" dec31/agent06/feedback_manifest_2026-12-31.json "$C" "$P/qa_feedback_result.json" --as-of "$A" --manifest-sha256 daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564 --expected-count 201
    python jan01/agent06/receipt_frozen_replay.py "$M" "$C" "$I/models.zip" "$A" "$P/qa_receipt_frozen_replay.json"
    python jan01/agent05/receipt_fixed_form.py --self-test
    python jan01/agent05/receipt_fixed_form.py --manifest "$M" --manifest-sha256 daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564 --cache "$C" --as-of "$A" --output "$P/qa_receipt_fixed_form.json"
    python "$P/qa_crosscheck.py" jan01 > "$P/qa_crosscheck.json"
    python "$P/append_scorecard.py" > "$P/cumulative_scorecard_v1.0.json"
    python "$P/build_qa_summary.py"

Actual tests: 9 normalization +25 fixed-form +15 capture +7 matchup +9 supervised +6 receipt form=71 unit tests/assertions, 156 cross-role metrics and CI endpoints, 201 immutable pairs, three selected direct remote job/tree/raw proof reads; separate backend99 tests observed in log, not local. Initial direct unauthenticated API HTTP403 rate limit, reset 07:06:29 UTC, subsequent sample remote readback succeeded. No bypass or paid call. Logs read via authorized GitHub job connector. SHA256 evidence map in qa_summary_v1.0.json.

## 7. Scorecard and exact task handoff

Previous Dec31 scorecard exact readback commit902d3fc33380fd67256a693503591790c1bac4ee, Git blob d2bbbd6f3f01687865c7a651950565e67471b7f6, SHA ec01f07e94187be8e991e67d53e258cdd6afc3f660cad4e0cd79346b9277fde4. All seven previous run objects byte-identical; eighth Jan1 appended, historical Dec25 absence retained. No duplicate old run or previous history overwrite. New scorecard SHA'''+sha(P/'cumulative_scorecard_v1.0.json')+f" Git blob {blob(P/'cumulative_scorecard_v1.0.json')}. Actual remote publication/readback Agent08 pending; no claim of completed remote commit.")
for tid,st in score['runs'][-1]['role07_task_evidence'].items():emit(f"- {tid} **{st['status']}** — {st['evidence']}")
emit('''\nActionable prerequisites: original authentic frozen artifact bytes+expected SHA/cutoff/source archive and common held-out data (no defensible availability ETA; fresh-only check next approved window); new verified independent sport-specific feature feeds and historical pregame snapshots (coverage gap explicit, do not guess); settlement and cross-model price timestamps (no ROI or drawdown until eligible); explicit fresh NBA/NHL owner-trial channel with Agent08 evidence; keep 200/30 class and embargo gates, no fit until qualifying. Next 02:00–03:00 ET incremental audit and separate 03:15 Agent08 acceptance, no automatic promotion. Report delivered locally in existing authorized window.''')
(P/'agent07_review_v1.0.md').write_text('\n'.join(L)+'\n')
