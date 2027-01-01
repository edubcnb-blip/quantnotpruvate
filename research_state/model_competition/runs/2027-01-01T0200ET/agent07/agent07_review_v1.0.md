# Agent 07 independent validation — January 1, 2027 v1.0

**Assignment:** Independently validate Agent05 and Agent06, protocol normalization, source/time/event/price and significance gates, preserve previous scorecard history and hand it to Agent08. Actual independent role07 execution within 02:00–03:00 ET. No production/deployment, private ledger, paid API, wager, model change or retraining workaround. Remote writes and remote readback are Agent08's responsibility.

**Decision: BLOCKED original frozen competition; keep Champion.** All six official metrics and weighted total remain null for both, zero original matched cases in every league, zero qualifying blocks. Original frozen Challenger artifact bytes/hash/cutoff not recovered. Distinct no-fit research and stale Dec28 replacement never substitute for the official model.

## 1. Immutable protocol, source and estimator identity

Read Dec26 register intake blob 7983fb6291b465d8be4330f7a92314ba5bcc93fe; user supplied exact task IDs, historical register labels not newly certified. Protocol v1.0 SHA256 ab05412340a68f7a0db848b1c33662939f24a2a9988e45d92997bf6264db5f46, commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316, Git blob 064417a531ca8278b98e297b197063fc099723d6, readback matches prior. Fixed log loss25%, Brier20%, ROI20%, accuracy15%, calibration10%, drawdown10%; 9/9 normalization assertions. Same frozen hashes, identical eligible event/odds/timestamps, T−4h to T−60m, 24h embargo, >=200 graded and >=20 UTC days per sport, >=90% paired coverage, >=100 actual settled paper selections on >=20 days, paired 10k UTC-day bootstrap and two nonoverlapping qualifying blocks plus explicit approval. No relaxation or renormalization with missing metrics.

Main pin 6373494f803c24038871e297bcfdfc84383a45c7, four exact independent Git blob and SHA256 checks:

|Input|Git blob|SHA256|
|---|---|---|
|outcome_predictions.json|3ecd61191e0e3ea31c6c53778e9c3341125b7137|ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146|
|historical_results.json|92e4da06c97101079c5037d07b1931f1fe20e621|f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde|
|models.zip|3e2fc6142bf899b62d6f4d11f18c544c2d825815|60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338|
|expanded_stats.json|fcca5a3f67e662bad2829da5e244a992894f2085|2e37e9f73cc034398b14d6c74c86ef35e0242249a8ad7ce2ef03b8710465128f|

Active Champion estimator member SHA256 by sport:
- NBA: NBA_LR.joblib e20ce50dcdaa38e7b112b45d5983ee9e75e85b582af09fad123e3fbc54914258
- NHL: NHL_RF.joblib 59c910a788bb719fde537298a02f66831d2b8a0cb2a75eec4f8b3be4007aaf2e
- NFL: NFL_RF.joblib 9508107a9cfba482cd44ea12267f684c603032a0ad1db23ea871842f25588cb4
- NCAAF: NCAAF_RF.joblib 1dc52e33bb60b62d7cf5b1333386f821a207501b21a24252f93e440b35d8ddf7
- NCAAB: NCAAB_RF.joblib 0c13d4a68327cd72c247136958ef16cdcfae68a98c6f9b80fe785a0c2bdbb3a7

Five separate incumbent estimators, but all share the existing eight win-rate/margin/sample-derived feature schema. Explicit H2H, recent form, rest, availability, market or opponent/pace adjusted advanced efficiencies are absent from model inputs. No pooling/tuning new sport weights. Export declared source cutoff Dec1 03 UTC is not independently verified original training lineage.

## 2. Champion frozen historical replay — actual independently executed

1,747/1,747 archived predictions reproduced to 1e−10 (1,041 original, 706 captured lock); max error 2.22e−16. All 156 aggregate/per-sport metric and confidence endpoint cross-checks agree with Agent06 to 1e−12. Eligibility differs from artifact replay. Original +62 and observed lock +61 from Dec31. Original excluded: 248 nongraded binary, 28 unverified/absent finals, 1 mismatch/tie. Observed lock excludes 113 outside window/policy, 24 unverified finals, 9 nongraded; no overlap pooling.

|Sport|Original n/correct/accuracy|Observed-lock n/correct/accuracy|Lock Brier|Lock LL|Lock ECE|Lock acc CI95|
|---|---|---|---:|---:|---:|---|
|NBA|122/79/64.75%|86/52/60.47%|0.230712|0.652149|0.118548|46.97%–71.95%|
|NHL|102/56/54.90%|83/47/56.63%|0.241921|0.676632|0.091753|45.35%–67.74%|
|NFL|32/23/71.88%|28/21/75.00%|0.176214|0.520729|0.173952|53.57%–100.00%|
|NCAAF|25/15/60.00%|21/14/66.67%|0.194466|0.572883|0.142563|44.44%–85.71%|
|NCAAB|483/358/74.12%|342/246/71.93%|0.189060|0.553616|0.044564|64.94%–81.01%|

Original descriptive aggregate 531/764 69.50%, 17 UTC days, Brier 0.196566, LL 0.571200, ECE 0.052727.

Locked descriptive aggregate 380/560 67.86%, 15 UTC days, Brier 0.202852, LL 0.586058, ECE 0.044883.

Identical 560 events, original 374 vs lock 380 correct; +1.07pp CI95 −0.85 to +2.57pp (10,000 UTC-day-block resamples), no proven model improvement. Among 706 recorded lock rows: 371 LATE, 41 ON_TIME, 294 no status; only 39 eligible time-window confirmations, zero verified confirmed-lock publications. No historical paired price fields. Separate published-receipt forecast evidence below is not proof of verified lock publication.

Latest successful backend run53100944503/job164433583342: 99 tests log; verified durable publication 06:33:00.2994514 UTC at exact main pin, receipt captured 06:32:52 UTC, independent remote readback 22 current moneyline quote pairs (not historical matched settlement).
- research_state/backend_runs/2027-01-01/53100944503.1.json Git blob b1cb9f63598551cd4a3e2663ccc2456b1e8b9000, SHA256 43bc82773bb3dfed539274e55d7c5538915d5057136342b7f25aa0cc7e7453af.
- research_state/backend_runs/2027-01-01/53100944503.1.json.gz Git blob 93d3fcd8a4f3056eeec877d741360325c4431a36, SHA256 081941255cf16dc03555275ab7c183547d14a80b4daf7b6297ea59553c72b99b.
- research_state/model_competition/runs/2026-12-31T0200ET/cumulative_scorecard_v1.0.json Git blob d2bbbd6f3f01687865c7a651950565e67471b7f6, SHA256 ec01f07e94187be8e991e67d53e258cdd6afc3f660cad4e0cd79346b9277fde4.

## 3. Original Challenger versus separate replacement and owner trial

Original eligibility gate executed exit2: no genuine original bytes, expected SHA, cutoff/lineage, read-only ledger evidence; original existence elsewhere unknown, not equivalent to proving deletion. No old historical sweep. New V4 Dec31 run52969521875/job164001775954 time gate at 13:03:37 UTC outside window; train and verify skipped. Jan1 backend restored prior Dec28 trained cache and prior research archive, not original. Dec28 training time 05:13:03.955842 UTC and pinned 48h freshness expiry Dec30 05:13:03.955842 UTC; restore not refresh. Separate V4 package includes Torch, no exact bundle bytes or verified training cutoff available to independent offline replay. Two scoped direct GET cache prefixes independently read back after rate limit reset: only Dec28 V4 cache ID12849107581,635328 bytes created 05:13:29.412626 UTC, and audit ID12849075850,2799 bytes created 05:12:27.994076 UTC. Read-only cache metadata is not original artifact bytes.

Independent exact latest V4_SHADOW log: 109 unchanged historical paired rows, not new original matched rows, all KEEP_CHAMPION, 1–3 paired days, no calibrated sample or CI.

|Sport|Pairs|Champion acc/Brier/LL|Replacement acc/Brier/LL|
|---|---:|---|---|
|NBA|13|76.92%/0.185287/0.556603|69.23%/0.201044/0.584945|
|NHL|18|61.11%/0.237676/0.667791|55.56%/0.305073/0.823173|
|NFL|1|100.00%/0.008807/0.098546|100.00%/0.086204/0.347581|
|NCAAF|5|60.00%/0.228185/0.648015|40.00%/0.309087/0.823239|
|NCAAB|72|83.33%/0.123197/0.389371|81.94%/0.109113/0.352247|

Both NBA and NHL replacement worse on all three measures; no qualifying out-of-training equivalence. Dec28 audit candidates on NBA170/NHL181 historical holdout were distinct methods and not this fitted bundle; no backtest substitution.

Owner NBA/NHL separate TRACK_ONLY trial remains unevidenced in current production selections: latest shadow log TRACK_ONLY, production UNCHANGED, production_selected=0. Current public export all 243 available forecasts v1.6_raw (NBA24, NHL24, NFL14, NCAAF7, NCAAB174); 8 additional NCAAB rows unavailable. Agent08 owns full-slate/explicit separate trial path; not all current games have forecast, and no stale package bypass. Current official locks unchanged; no assignment to NFL or NCAA. 

## 4. Separate no-fit form diagnostics, prospective captures and matchup

25 fixed-form tests passed, model SHA92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46. Output agrees byte-for-byte with Agent05. Original 410 matched overall Champion69.51% → fixed67.07%; observed-lock 385 matched Champion70.13% → fixed66.10%; distinct diagnostic denominator with missing IDs, not strict publication lineage. Observed cohort:
|Sport|n|Accuracy Champion→fixed|Brier|Log loss|
|---|---:|---|---|---|
|NBA|61|62.30%→66.39%|0.227767→0.215809|0.646083→0.616505|
|NHL|60|60.00%→51.67%|0.241316→0.256556|0.675479→0.705487|
|NFL|15|60.00%→66.67%|0.200987→0.244244|0.569423→0.684057|
|NCAAF|21|66.67%→47.62%|0.194466→0.247733|0.572883→0.686067|
|NCAAB|228|75.88%→71.49%|0.177252→0.185780|0.525689→0.548902|

NBA observed improvement not reproduced on original 71 events, 64.79→63.38%; NHL fixed lower. Prospective capture wrapper SHA9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb, 15 tests; two-event v1 immutable grade both 1/2, fixed Brier .370114/Loss .949523 worse than incumbent .269944/.734091; both quotes older than 1800s (NHL1823.677137s, NBA1831.837977s), neither has bookmaker timestamp, 0 strict 1800s pairs. Legacy v2 137 graded, 1 pending, 2 excluded; 71.53% with half-credit exact ties, NBA25 70%, NHL25 52%, NFL10 70%, NCAAF5 20%, NCAAB72 82.64%. All140 legacy probabilities reproduce v1 formula max 2.22e−16; not v2 source hash proof. Two overlapping events; no pooling. Grades agree role05 except actual runtime timestamp. No official ROI/drawdown.

Separate historical matchup 7 tests passed, exact unchanged algorithm 20% form/10% H2H research prior; final-start proxy not pregame publication. NBA53 (both form19, H2H5): H2H no changed calls, LL delta −.000587 CI95 [−.002900,+.001644]; form slight harm. NHL49 (form6,H2H4): combined +1 correct, +2.04pp CI [0,+9.68pp], LL delta −.001403 CI [−.004262,+.000068]. CIs include zero; sparse coverage, no fitted weight or promotion.

### Independent first-published receipt-matched fixed-form trial (new, separate)

Agent05 added exact archived receipt matching, no-fit. Reexecuted its script SHAf54a2f7521cb97ca5fa8621eb7b98261c90d1898f73b4edc5d762cfa99b41282, 6/6 tests passed. 284 matches from 201 verified receipt/snapshots, no exclusions. Independently compared all event, metric and CI fields exactly equal to role05 SHA e1e5a5571917034667a97a73b9183846bdb4fad2e82ff74fdde2b2d8dc0a7291 except the actual as-of (role05 07:08:19Z, role07 07:06:51Z); all 284 records match. Independent first-published exact event/home/away/start/cutoff and label receipt checks. This is stronger evidence than final-start proxy, but provider feature source clocks/true original training lineage not certified and no official matched prices.

|Sport|n|Accuracy Champion→fixed|Brier|Log loss|Days|H2H any/min3|
|---|---:|---|---|---|---:|---|
|NBA|51|68.63%→71.57%|0.212046→0.199038|0.613085→0.580204|8|5/0|
|NHL|49|63.27%→55.10%|0.236045→0.247787|0.664560→0.687046|7|4/0|
|NFL|14|57.14%→64.29%|0.214225→0.247580|0.600547→0.690933|5|0/0|
|NCAAF|17|70.59%→52.94%|0.191989→0.242980|0.570034→0.678540|7|0/0|
|NCAAB|153|71.90%→68.30%|0.189488→0.194692|0.552016→0.566651|5|0/0|

NBA fixed-form 2.94pp better point accuracy, but 95% day-block CI −6.33 to +14.89pp. Brier delta −.013008 CI [−.018811,−.003374], LL delta −.032881 CI [−.046277,−.010200], promising probability loss diagnostic only, n51/8 days and no independent confirmatory block. NHL significantly weaker point estimates (accuracy −8.16pp; Brier and LL worsened) with CIs crossing0. NFL accuracy improved but loss much worse, neither college improved. No sport reached H2H>=3; directional signs are not calibrated probabilities. These five separate descriptions do not validate a common sport formula. No pooled accuracy or official score.

## 5. Supervised feedback, source provenance, exact pregame coverage

Pinned supervised_feedback.py SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1, 9 self-tests. Manifest daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564, previous166 unchanged +35 fresh, unique201 archived pairs. Independently verified all402 Git blobs plus201 compressed SHA256, source/path/timestamps/sides. Sample three fresh actual successful job publication lines 163850536828,164177769323,164433583342 independently retrieved exact commit trees and raw receipts/snapshots; all verified. As-of actual 2027-01-01T07:06:51Z. Independent inspect counts equal and feedback result byte-identical to Agent06 SHAee06db837f771cfab97df72fc2912a8d3cb89bf7752543c5f6b0ca43800e58e2. 288 eligible distinct forecasts, 284 matched,3 pending,1 conflicting. No duplicate official events by model.

|Sport|Matched|24h embargo-ready|Classes0/1|Max historical train at test|Exact context/form/rest/venue|Advanced explicit fields|
|---|---:|---:|---|---:|---|---:|
|NBA|51|42|15/27|36|51/51/51/51|0|
|NHL|49|41|14/27|36|49/49/49/49|0|
|NFL|14|13|6/7|13|14/14/14/14|0|
|NCAAF|17|13|6/7|11|17/17/17/16|0|
|NCAAB|153|114|30/84|78|153/153/153/153|0|

All groups insufficient 200 verified embargo-ready, min30 each class. NCAAB first meets class minimum, 114 training-ready; still no fit or out-of-sample calibration. No coefficients or paired scored evaluation. 284 exact expanded snapshots with recent form/rest, 283 venue, zero explicit advanced team-stat feature groups in archive. NBA pace/eFG/lineups, NHL 5v5 xG/goalie/PP-PK, NFL EPA/QB/weather, NCAAF adjusted efficiency/optouts, NCAAB four factors/opponent/tempo/roster unavailable. Timestamped supply, per-sport distinct feature schemas, missing data and robust event identity are blockers, not proof such features lack predictive value.

### First-published exact frozen Champion replay

Agent07 reexecuted Agent06's receipt replay, 284/284 inputs replayed within 1e−10, no exclusions, zero missing expanded context. Independent output SHA436b5c3ffece807358f67956694e7930c32d67f7f3d5a84d87d9b16c0a6cf94c, cross-role all fields agree within 1e−12. Verified pre-cutoff first-published predictions are not confirmed pick locks.

|Sport|n|Accuracy|Brier|LL|
|---|---:|---:|---:|---:|
|NBA|51|68.63%|0.212046|0.613085|
|NHL|49|63.27%|0.236045|0.664560|
|NFL|14|57.14%|0.214225|0.600547|
|NCAAF|17|70.59%|0.191989|0.570034|
|NCAAB|153|71.90%|0.189488|0.552016|

No official original pair, prices, settlement or training provenance. Overlap with other cohorts not pooled.

## 6. Actual commands and tests

Executed locally from workspace root; raw public repository GET only. Variables P=jan01/agent07, I=jan01/inputs, M=jan01/agent06/feedback_manifest_2027-01-01.json, C=jan01/agent06/archive_cache, A=2027-01-01T07:06:51Z. Other SHA arguments below recorded pinned bytes.

    python jan01/agent07/independent_replay_qa.py jan01/inputs > jan01/agent07/qa_replay.json
    python jan01/agent07/check_frozen_challenger.py --bundle jan01/agent07/original_recovery_inputs/bundle.joblib --manifest jan01/agent07/original_recovery_inputs/manifest.json --ledger jan01/agent07/original_recovery_inputs/ledger.json --evidence dec28/agent05/challenger_report_v1.0.json
    PYTHONPATH=dec29/agent05 python -m unittest discover -s dec29/agent05 -p test_agent05_form_challenger.py -v
    python dec29/agent05/agent05_prospective_capture.py test
    python dec29/agent05/agent05_form_challenger.py "$I/outcome_predictions.json" "$I/historical_results.json" --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146 --finals-sha256 f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals "$I/historical_results.json" --finals-sha256 f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde --source-commit 6373494f803c24038871e297bcfdfc84383a45c7 --output "$P/qa_capture_v1_grade.json"
    python dec29/agent05/agent05_prospective_capture.py grade --capture dec29/agent05/inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals "$I/historical_results.json" --finals-sha256 f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde --source-commit 6373494f803c24038871e297bcfdfc84383a45c7 --output "$P/qa_legacy_v2_grade.json"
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

Previous Dec31 scorecard exact readback commit902d3fc33380fd67256a693503591790c1bac4ee, Git blob d2bbbd6f3f01687865c7a651950565e67471b7f6, SHA ec01f07e94187be8e991e67d53e258cdd6afc3f660cad4e0cd79346b9277fde4. All seven previous run objects byte-identical; eighth Jan1 appended, historical Dec25 absence retained. No duplicate old run or previous history overwrite. New scorecard SHAf47b9d0ac5a7baf28611a3852cbecfa38634e657d79dd1a996a58762a4940c21 Git blob b0d143d510187138249311c0e8c283c7640c32a4. Actual remote publication/readback Agent08 pending; no claim of completed remote commit.
- 07.01 **VERIFIED_EXISTING** — Exact protocol blob and nine normalization assertions; no changes.
- 07.02 **PASS_SCOPED_DIAGNOSTIC** — 1,747/1,747 exact archived Champion replay; independent 156 metric/CI endpoints cross-check against role06.
- 07.03 **BLOCKED** — Original frozen package bytes/hash/cutoff unavailable. Dec28 separately trained cache restored by Jan1 run, not original; fresh Dec31 train/verify skipped.
- 07.04 **BLOCKED** — Zero strict original-model paired event rows.
- 07.05 **PARTIAL** — 39 eligible timestamp-timely diagnostic lock confirmations, zero verified publications; original outcome locks contain no odds.
- 07.06 **PARTIAL** — 10k UTC-day bootstrap descriptive same-event incumbent diagnostics; not Challenger qualification.
- 07.07 **LOCAL_READY_AWAITING_REMOTE_READBACK** — Exact seven prior dated run objects preserved byte-identical; coordinator publishes only dated reports; previous reports and root cumulative unchanged.
- 07.08 **BLOCKED** — Official matched samples zero all sports; no superiority.
- 07.09 **PARTIAL** — Protocol thresholds immutable; no qualifying blocks/promotion; separate owner TRACK_ONLY trial not certification.
- 07.10 **RECOMMENDATION_ISSUED_NO_PROMOTION** — Hold original frozen Champion; no superiority demonstrated; handoff to coordinator.

Actionable prerequisites: original authentic frozen artifact bytes+expected SHA/cutoff/source archive and common held-out data (no defensible availability ETA; fresh-only check next approved window); new verified independent sport-specific feature feeds and historical pregame snapshots (coverage gap explicit, do not guess); settlement and cross-model price timestamps (no ROI or drawdown until eligible); explicit fresh NBA/NHL owner-trial channel with Agent08 evidence; keep 200/30 class and embargo gates, no fit until qualifying. Next 02:00–03:00 ET incremental audit and separate 03:15 Agent08 acceptance, no automatic promotion. Report delivered locally in existing authorized window.
