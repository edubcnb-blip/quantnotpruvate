# Agent 07 independent validation — December 31, 2026 v1.0

**Assignment**: separately verify frozen Champion/Challenger and identical-time event, odds and provenance gates; preserve protocol, append cumulative scorecard; independently re-execute authorized separate research. Actual separate role07 execution in owner 02:00–03:00 ET window. No production/deployment, paid API, wager, private ledger, model change or retraining workaround; remote append/readback is Agent08's responsibility.

**Decision: BLOCKED — original frozen models not comparable.** Hold original Champion. Official six metrics and weighted total null for both; zero strict pairs and qualifying blocks in every sport. Neither logs, temporary Torch replacement, standalone accuracy, retrospective diagnoses nor fixed-form can substitute for original frozen Challenger.

## 1. Immutable inputs and unchanged gates

Read Dec26 register intake blob 7983fb6291b465d8be4330f7a92314ba5bcc93fe; exact IDs subsequently supplied by owner (source status labels not newly certified). Protocol v1.0 commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316, Git blob 064417a531ca8278b98e297b197063fc099723d6, SHA256 ab05412340a68f7a0db848b1c33662939f24a2a9988e45d92997bf6264db5f46. Fixed weights log loss25%, Brier20%, ROI20%, accuracy15%, calibration ECE10%, drawdown10%; fixed normalization 9/9 assertions passed. No renormalization with missing metrics. Same frozen hashes, pregame identities/sides/time/quotes, T−4h to T−60m publication, chronological 24h embargo, >=200 graded and >=20 UTC days per sport, >=90% paired coverage, >=100 actual settled paper selections on >=20 days, paired 10k day-block bootstrap; promotion requires two nonoverlapping qualifying blocks, credible superiority and owner approval. No gate relaxed.

Pinned main fbdbf1f8b089e9b533d50e03098f507f620d914b:

|Input|Git blob|SHA256|
|---|---|---|
|outcome_predictions.json|4695ba36f0b4ed70c0d101fe4558af28982fc3ff|7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842|
|historical_results.json|db2473ad2f8745bfd16feac962664f7290bb4627|cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922|
|models.zip|3e2fc6142bf899b62d6f4d11f18c544c2d825815|60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338|
|expanded_stats.json|a637a6453a4957d5cbf7a897f000cdede4038681|1d34a5f033d07d094b39e6435f9e945808d3e2756e8189b4b8ba6b64cb5556d7|

Five separate Champion logistic/random forest estimators, same immutable package: NBA LR e20ce50dcdaa38e7b112b45d5983ee9e75e85b582af09fad123e3fbc54914258; NHL RF 59c910a788bb719fde537298a02f66831d2b8a0cb2a75eec4f8b3be4007aaf2e; NFL RF 9508107a9cfba482cd44ea12267f684c603032a0ad1db23ea871842f25588cb4; NCAAF RF 1dc52e33bb60b62d7cf5b1333386f821a207501b21a24252f93e440b35d8ddf7; NCAAB RF 0c13d4a68327cd72c247136958ef16cdcfae68a98c6f9b80fe785a0c2bdbb3a7. All use only eight win-rate, margin and sample-derived features; no H2H, recent form, rest, availability, market, opponent/pace adjusted efficiencies explicit. Shared schema is a deficiency; no shared replacement weight/fit. Declared source cutoff Dec1 03:00 UTC, original training lineage unverified.

## 2. Independently executable Champion replay

1,632/1,632 archived predictions reproduced to 1e−10 (990 original, 642 lock). Maximum error 2.22e−16. 156 standalone metric/CI endpoint comparisons with Agent06 agree to 1e−12. Current eligible original 702, observed-lock 499, both +57 since yesterday. No duplication or shared denominator. Original exclusions: 262 not binary graded, 25 unverified/absent final, 1 mismatch/tie; observed-lock exclusions 113 outside window/policy, 21 unmatched/unverified finals, 9 ungraded.

|Sport|Original n, correct, accuracy|Observed-lock n, correct, accuracy|Lock Brier|Lock log loss|Lock ECE|UTC-day bootstrap accuracy CI95|
|---|---:|---:|---:|---:|---:|---:|
|NBA|113,73,64.60%|77,46,59.74%|.235914|.663199|.120679|47.06–71.79%|
|NHL|94,50,53.19%|75,40,53.33%|.246987|.686983|.115493|44.59–61.33%|
|NFL|31,22,70.97%|27,20,74.07%|.182547|.537237|.177718|51.85–94.44%|
|NCAAF|21,12,57.14%|17,11,64.71%|.202694|.590440|.111864|47.37–84.62%|
|NCAAB|443,337,76.07%|303,224,73.93%|.179941|.531849|.051249|67.15–81.59%|

Aggregate descriptive only: original 494/702 70.37%, Brier .192424, LL .561341, ECE .053990 on 16 days; observed-lock 341/499 68.34%, Brier .199571, LL .577722, ECE .058145 on 14 days. On identical 499 events original 337 vs lock 341 correct, delta +0.80pp, day-block bootstrap 10,000 seed 20261224 CI95 −0.96 to +2.42pp, no causal proof. Only 34 eligible timestamp-timely lock confirmations; 35 ON_TIME among all rows, zero verified confirmed-lock publications, 323 eligible lock stable capture/final IDs match and no historical odds fields. NHL diagnostic loss near uninformed .693147; broad NBA/NHL confidence intervals signal need for distinct research; not verified net profitability.

Latest run52918215689/job163831792143 log proof 2026-12-31T06:47:43.2924003Z VERIFIED_DURABLE_RESEARCH_RECEIPT fbdbf1f8b089e9b533d50e03098f507f620d914b research_state/backend_runs/2026-12-31/52918215689.1.json. Independent HTTP200 raw receipt and gzip match immutable blobs 78d6ed1abd56767829403d0e4c8f142da9036666 and 7efdb5ec738a5de20468247d7d6c0a0b9fe5ba5b, SHA256 98af6baa68d6e35e498b5da9e251163017696e65dcec93d3cfe27fd534d6631a and b9d9c8abb651136da9f4da97d4320cb7471b89a249186266875f6f6297cc87c4; captured 06:47:37 UTC. 27 current moneyline quote pairs—not historical matched settlement for official ROI/drawdown.

## 3. Original frozen Challenger and separate replacement

Read-only scoped cache GET and new workflow/artifact queries: only prior Dec28 cache ID12849107581, 635328 bytes, restored 06:46:35 UTC and audit ID12849075850, both same prior cache; neither original bundle byte SHA nor training cutoff available. Original existence elsewhere unknown. No new model artifact from fresh two runs; original prerequisite gate exit2. Fresh Dec30 V4 run52753252182/window163275240419 at 12:48:37.4000166 UTC explicitly deferred training outside window. Train/verify skipped. No duplicate historic sweep, no new model training.

Latest replacement log independently fetched and matches Agent05 exact V4_SHADOW JSON. Dec28 trained package includes Torch for most sports (not original). Prior logged train time 2026-12-28T05:13:03.955842Z and pinned adaptive_v4.py MAX_AGE=48h (expiry Dec30 05:13:03.955842Z), cache restore cannot refresh age. No exact replacement SHA, cutoff or timestamped out-of-training features allowing offline replay. 109 historical log-only pairs unchanged from Dec30, not new or original; all KEEP_CHAMPION, no calibrated samples or CI:

|Sport|Pairs|Champion acc./Brier/LL|Dec28 replacement acc./Brier/LL|
|---|---:|---|---|
|NBA|13|76.92%/.185287/.556603|69.23%/.201044/.584945|
|NHL|18|61.11%/.237676/.667791|55.56%/.305073/.823173|
|NFL|1|100%/.008807/.098546|100%/.086204/.347581|
|NCAAF|5|60%/.228185/.648015|40%/.309087/.823239|
|NCAAB|72|83.33%/.123197/.389371|81.94%/.109113/.352247|

NBA and NHL replacement inferior on all three metrics; paired days 1–3 not enough. Dec28 retrospective candidates NBA170/NHL181 were distinct methods, not exact restored package. Original strict pairs zero per sport; no fabricated metrics.

Owner NBA/NHL TRACK_ONLY trial unevidenced on pinned main: actual production_selected=0, production UNCHANGED, no v4_promotion.json/owner_trial path; run_backend.py transforms only when reviewed approval file exists, adaptive_v4.py checks exact review and actual fresh candidate; defaults to incumbent. Current 256 forecasts all v1.6_raw (NBA25 LR/NHL27 RF/NFL3 RF/NCAAF11 RF/NCAAB190 RF), 14 NCAAB unavailable. Agent08 must separately implement/verify explicit research channel and authentic fresh package; cannot bypass gate or use stale package. No NFL/college change.

## 4. Separate no-fit form and matchup

25 fixed-form tests, source SHA92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46. Independent output byte-identical to Agent05. Original 350 matched (overall form69% vs Champion71.14%); observed-lock 325 (form67.85% vs Champion71.38%), overlapping, 10 UTC days each; not strict point-in-time. Per-sport observed n, Champion→form accuracy/Brier/log loss:

|Sport|n|Accuracy|Brier|Log loss|
|---|---:|---|---|---|
|NBA|52|61.54→65.38%|.234959→.229261|.661397→.646954|
|NHL|52|55.77→51.92%|.248530→.260090|.690229→.713602|
|NFL|14|57.14→64.29%|.214970→.256090|.604737→.709453|
|NCAAF|17|64.71→47.06%|.202694→.251630|.590440→.694869|
|NCAAB|190|80→75%|.160137→.175782|.485044→.527155|

NBA observed improvement not reproduced on 62 historical originals, form62.90% vs champion64.52%; NHL not improved. Separate prospective wrapper SHA9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb, 15 tests. V1 2-event capture unchanged graded, both 1/2 correct; form Brier .370114 and LL .949523 worse than Champion .269944/.734091. Both quotes >1800 seconds old (1823.68s/1831.84s), no bookmaker timestamp. Legacy v2 137 graded, 71.53% half-credit ties, 1 pending and 2 excluded; NBA25 70%, NHL25 52%, NFL10 70%, NCAAF5 20%, NCAAB72 82.64%. All 140 probabilities match v1 formula to 2.22e−16, not proof of v2 source; overlap V1's two events. Grade outputs match Agent05 except actual execution timestamp; no pooling, no official price/pairing or ROI.

Separate no-fit final-start-proxy matchup diagnostic 7 tests, independent output byte-identical; 10k paired UTC-day bootstrap. NBA44 (form10/44, H2H4/44) zero changed winners, H2H LL delta −.000305 (CI95 −.003145,+.003602); adding form slightly worse. NHL41 (form1/41,H2H3/41), H2H alone +1 correct, +2.44pp CI95 [0,+6.06pp], LL delta −.000612 CI [−.001765,+.000231]; both cancels improvement. No tuning or promotion; no arbitrary fixed percentages or applying formula to NFL/college.

## 5. Supervised feedback and feature coverage — separate research

Pinned supervised_feedback.py SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1; self-test 9 passed. Manifest SHA94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0, exact prior 130 unchanged +36 verified fresh entries. Actual as-of 2026-12-31T07:08:18Z. Reexecuted pinned inspect and feedback; output byte-identical to Agent06 SHA d805c9bac0c541bc3ce3ec7aa4030f641103eb46f7473075825f292bbe0b0b13. Independently parsed all 166 receipt/snapshot pairs, verified all 332 Git blob hashes and 166 snapshot SHA256, exact sides/event/model/timestamps, first publication by actual T−60m cutoff and subsequent immutable final. Three sampled fresh jobs 163101354783,163481394694,163831792143 directly verified exact publication line, commit tree and raw blob bytes, documented in qa_feedback_selected_readback.json; no duplicate old sweep.

225 eligible forecasts, 223 matched labels, 1 pending, 1 disputed; no fit, no new calibration coefficients. All sport/model gates below 200 verified +30 per class:

|Sport|Matched|24h embargo-ready|Class0/1|Max historical train at test|Context/form/rest/venue|Advanced explicit fields|
|---|---:|---:|---|---:|---|---:|
|NBA|42|36|13/23|27|42/42/42/42|0|
|NHL|41|36|12/24|25|41/41/41/41|0|
|NFL|13|13|6/7|4|13/13/13/13|0|
|NCAAF|13|10|5/5|7|13/13/13/12|0|
|NCAAB|114|71|11/60|19|114/114/114/114|0|

All 223 exact contexts with complete recent form and rest; 222 venue; zero explicit advanced groups independently checked in each sport. No NBA pace/four factors/availability, NHL goalie/xG/PP-PK, NFL EPA/QB/pressure/weather/special teams, NCAAF adjusted efficiency/conference/optouts, NCAAB adjusted efficiency/tempo/four factors/roster explicit fields in this archive. This is a verified pregame feature-coverage blocker, not evidence that these fields have no predictive value. Need distinct per-sport timestamped source schemas, robust IDs and validated historical feature availability; do not guess. Calibration fit did not execute due actual gates; paired walk-forward metrics null.

## 6. Actual commands and test counts

From workspace root, independently executed commands (same pinned input bytes). No private data read, no remote writes:

    python dec31/agent07/independent_replay_qa.py dec31/inputs > dec31/agent07/qa_replay.json
    python dec31/agent07/check_frozen_challenger.py --bundle dec31/agent07/original_recovery_inputs/bundle.joblib --manifest dec31/agent07/original_recovery_inputs/manifest.json --ledger dec31/agent07/original_recovery_inputs/ledger.json --evidence dec28/agent05/challenger_report_v1.0.json
    PYTHONPATH=dec29/agent05 python -m unittest discover -s dec29/agent05 -p test_agent05_form_challenger.py -v
    python dec29/agent05/agent05_prospective_capture.py test
    python dec29/agent05/agent05_form_challenger.py dec31/inputs/outcome_predictions.json dec31/inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842 --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals dec31/inputs/historical_results.json --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 --source-commit fbdbf1f8b089e9b533d50e03098f507f620d914b --output dec31/agent07/qa_capture_v1_grade.json
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals dec31/inputs/historical_results.json --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 --source-commit fbdbf1f8b089e9b533d50e03098f507f620d914b --output dec31/agent07/qa_legacy_v2_grade.json
    python dec29/model_improvement/OmniQuant_Matchup_Feature_Audit.py --self-test
    python dec29/model_improvement/OmniQuant_Matchup_Feature_Audit.py --outcomes dec31/inputs/outcome_predictions.json --history dec31/inputs/historical_results.json --output dec31/agent07/qa_matchup_diagnostic.json
    python dec31/agent07/qa_matchup_ablation.py dec31/agent07/qa_matchup_diagnostic.json
    python dec30/agent06/supervised_feedback.py --self-test
    python dec30/agent06/supervised_feedback.py --manifest dec31/agent06/feedback_manifest_2026-12-31.json --cache dec31/agent06/archive_cache --inspect --output dec31/agent07/qa_feedback_inspect.json
    python dec30/agent06/supervised_feedback.py --manifest dec31/agent06/feedback_manifest_2026-12-31.json --cache dec31/agent06/archive_cache --as-of 2026-12-31T07:08:18Z --output dec31/agent07/qa_feedback_result.json
    python dec31/agent07/verify_selected_feedback.py
    python dec31/agent07/qa_feedback_time_gates.py dec31/agent06/feedback_manifest_2026-12-31.json dec30/agent06/feedback_manifest_2026-12-30.json dec31/agent06/archive_cache dec31/agent07/qa_feedback_result.json --as-of 2026-12-31T07:08:18Z
    python dec31/agent07/qa_archived_context.py dec31/agent06/feedback_manifest_2026-12-31.json dec30/agent06/feedback_manifest_2026-12-30.json dec31/agent06/archive_cache dec31/agent07/qa_feedback_result.json --as-of 2026-12-31T07:08:18Z
    python dec31/agent07/qa_crosscheck.py dec31 > dec31/agent07/qa_crosscheck.json
    python dec31/agent07/append_scorecard.py > dec31/agent07/cumulative_scorecard_v1.0.json
    python dec31/agent07/build_qa_summary.py > dec31/agent07/qa_summary_v1.0.json

Tests actually executed: 9 normalization assertions +25 fixed-form +15 prospective +7 matchup +9 feedback =65 tests/assertions; plus 156 cross-role metric/CI endpoint agreements and 166 archived pair checks, three new selected remote proof reads. Actual read-only GET scoped cache prefixes, V4 workflow runs/jobs, 2 fresh artifact lists, exact V4 and backend logs, prior scorecard immutable raw read, three selected job/tree/raw proofs. One guessed backend filename returned 404, corrected by exact actual run/job; not a service failure. Evidence hashes in qa_summary_v1.0.json. No raw private ledger or sensitive data pushed.

## 7. Task mapping and append-only handoff

07.01 VERIFIED_EXISTING protocol blob and normalization.
07.02 PASS_SCOPED_DIAGNOSTIC 1632 exact, 156 metric/CI endpoint crosscheck.
07.03 BLOCKED authentic original bytes/hash/cutoff unavailable.
07.04 BLOCKED zero original matched common corpus.
07.05 PARTIAL 34 diagnostic timely confirms, zero verified lock publications, no matched odds/settlement.
07.06 PARTIAL 10k day-block descriptive comparisons; official significance unavailable.
07.07 LOCAL_READY_AWAITING_REMOTE_READBACK. Dec30 scorecard exact immutable remote HTTP200, commit27f2c944a882addcc7a2dc29bc2409f643dbc225, Git blob0c16838bff6f57d80fe4b5134449c7743c0e82b6; prior SHA e3a8fb4b550503245f8f2e7283642f5f57b0efbd1246737067f599cd52de08b5; all SIX previous run objects byte-identical after seventh append, historical Dec25 absent preserved, root scorecard unchanged. New SHA ec01f07e94187be8e991e67d53e258cdd6afc3f660cad4e0cd79346b9277fde4 Git blob d2bbbd6f3f01687865c7a651950565e67471b7f6. Today links point to role subdirectories; Agent08 must verify actual remote commit/readback.
07.08 BLOCKED no official superior model by sport.
07.09 PARTIAL immutable promotion/rollback gates, no qualification.
07.10 RECOMMENDATION_ISSUED hold Champion; separate NBA/NHL track-only research once fresh verified legitimate replacement available, without deployment.

Actionable prerequisites: authentic original bytes/expected SHA/cutoff and verified historical source lineage (no defensible availability ETA; recheck fresh only next approved session); explicit separate owner-trial evidence path and authentic fresh package (Agent08); matched immutable time/event/price/settlement, missing advanced feature archive per sport; keep training 200/30-class, 24h embargo and all protocol gates. Continue newly verified receipts; no fit or claims until gates. Agent08 handoff ready in current 02:00–03:00 ET window and before 03:15 ET acceptance.

### Supplemental exact receipt-specific first-published frozen Champion replay

Agent06 added an explicit first-published replay separate from archived original/observed-lock. Agent07 re-executed its exact source, same manifest/as-of and package, and compared output bytes; 223/223 model inputs replayed within 1e−10, no exclusions, no missing exact expanded rows. SHA256 2ae46f38fd8af8acbe95d72d6302f330a84121265d91da520c70d606893a94e6. The actual forecast receipt publication is verified **for 223 forecasts**, which is distinct from verified publication of confirmed original pick locks (zero). Verified pre-cutoff forecast receipts make prospective feature/forecast diagnostics materially stronger than retrospective locks; still not original strict common cohort (missing original Challenger and odds/settlement/lineage). Do not pool these overlapping events with other cohorts.

|Sport|Verified forecast n|Accuracy|Brier|Log loss|
|---|---:|---:|---:|---:|
|NBA|42|69.05%|.217582|.624973|
|NHL|41|58.54%|.244166|.681137|
|NFL|13|53.85%|.230302|.640972|
|NCAAF|13|69.23%|.201988|0.592118|
|NCAAB|114|77.19%|.165397|.493614|

Actual command:

    python dec31/agent06/receipt_frozen_replay.py dec31/agent06/feedback_manifest_2026-12-31.json dec31/agent06/archive_cache dec31/inputs/models.zip 2026-12-31T07:08:18Z dec31/agent07/qa_receipt_frozen_replay.json
    cmp dec31/agent06/receipt_frozen_replay_result.json dec31/agent07/qa_receipt_frozen_replay.json

