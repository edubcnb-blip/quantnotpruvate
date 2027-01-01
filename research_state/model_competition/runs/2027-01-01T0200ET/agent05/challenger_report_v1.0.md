# Agent 05 independent Challenger report — 2027-01-01 v1.0
Assignment: original frozen Challenger read-only recovery and eligible replay; separate authorized fixed-form, legacy, receipt-published and NBA/NHL no-fit diagnostics. No training, deploy, wager, paid call, production or private-ledger changes. Pinned main 6373494f803c24038871e297bcfdfc84383a45c7; verified all four Git blob and SHA256 digests.
- public/outcome_predictions.json: blob 3ecd61191e0e3ea31c6c53778e9c3341125b7137; SHA256 ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146; 6042963 bytes
- public/historical_results.json: blob 92e4da06c97101079c5037d07b1931f1fe20e621; SHA256 f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde; 861858 bytes
- models.zip: blob 3e2fc6142bf899b62d6f4d11f18c544c2d825815; SHA256 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338; 745788 bytes
- public/expanded_stats.json: blob fcca5a3f67e662bad2829da5e244a992894f2085; SHA256 2e37e9f73cc034398b14d6c74c86ef35e0242249a8ad7ce2ef03b8710465128f; 389650 bytes

## Original frozen model: BLOCKED
Public scoped cache/artifact/release inventory GETs all HTTP200. No authentic original artifact/hash/cutoff accessible; existence elsewhere unknown (not proof of absence worldwide). No new package observed, only Dec28 trained cache and audit archive. Cache version is not a package byte digest. Gate exits 2; strict paired rows 0, all six metrics null (25% log loss, 20% Brier, 20% ROI, 15% accuracy, 10% calibration, 10% drawdown). No weighted score, promotion or retraining. Dec31 historical 109 are replacement log-only rows not original. No private ledger reads. Only paths explicitly absent under local recovered/ provided to gate.
Fresh V4 run52969521875, window job164001775954: 2026-12-31T13:03:37.7123263Z Outside approved overnight window; training deferred.; train and verify skipped. No historical workflow sweep.
Only previous Dec28 cache12849107581 omniquant-v4-trained-2026-12-28 and audit cache12849075850 found; latest last-access timestamps 2027-01-01T06:31:39.882748Z and 2027-01-01T06:31:41.032689Z. Artifact 18023023077 scorecard only, no release. Read-only scoped GET succeeds; bundle contents remain inaccessible.

## Distinct replacement: stale Dec28 package, logged evidence only
Prior verified run52229515327/job161514448137 reported actual Dec28 training 05:13:03.955842Z with Torch; training counts NBA483, NHL623, NFL228, NCAAF92, NCAAB1774. Source adaptive_v4.py unchanged SHA256 927fb87fc8baf931a27457c5dc86b79f3e089a1e6a4f01fd1cf2935696a4d99f MAX_AGE 48h; expired Dec30 05:13:03.955842Z. No verified byte SHA or exact training-data cutoff for this distinct replacement. Dec28 audits NBA170/NHL181 were retrospective candidates, not exact restored package. No exact offline out-of-training scoring possible. Restore does not renew validity.
- run 53091746057 / job 164404617087 @ 2027-01-01T05:02:58.159485+00:00: 319 ledger rows, 109 cumulative log pairs, 0 V4 selected.
- run 53096347730 / job 164419098987 @ 2027-01-01T05:47:50.618210+00:00: 319 ledger rows, 109 cumulative log pairs, 0 V4 selected.
- run 53100944503 / job 164433583342 @ 2027-01-01T06:32:47.060293+00:00: 319 ledger rows, 109 cumulative log pairs, 0 V4 selected.

|Sport|Log pair count|Champion acc/Brier/LL|Dec28 replacement acc/Brier/LL|
|---|---:|---|---|
|NBA|13|76.92% / 0.185287 / 0.556603|69.23% / 0.201044 / 0.584945|
|NHL|18|61.11% / 0.237676 / 0.667791|55.56% / 0.305073 / 0.823173|
|NFL|1|100.00% / 0.008807 / 0.098546|100.00% / 0.086204 / 0.347581|
|NCAAF|5|60.00% / 0.228185 / 0.648015|40.00% / 0.309087 / 0.823239|
|NCAAB|72|83.33% / 0.123197 / 0.389371|81.94% / 0.109113 / 0.352247|

All 109 logged pairs/metrics unchanged vs Dec31; CIs null, calibrated n=0, KEEP_CHAMPION. NBA/NHL worse in all three metrics. No pooling across sports or cumulative snapshots. No strict ROI/drawdown or statistical superiority. No separate owner-trial activation observed: run_backend.py routes only reviewed promotion path if file exists and freshness/gates pass. Pinned tree lacks v4_promotion.json and dedicated trial route; 0 V4 selections. Current public export 243 forecasts all v1.6_raw TRACK_ONLY; 8 unavailable rows. Owner NBA/NHL separate TRACK_ONLY trial requires exact verified fresh package; no NFL/college change.
Latest durable publication proof: 2027-01-01T06:33:00.2994514Z VERIFIED_DURABLE_RESEARCH_RECEIPT 6373494f803c24038871e297bcfdfc84383a45c7 research_state/backend_runs/2027-01-01/53100944503.1.json
- research_state/backend_runs/2027-01-01/53100944503.1.json: blob b1cb9f63598551cd4a3e2663ccc2456b1e8b9000; SHA256 43bc82773bb3dfed539274e55d7c5538915d5057136342b7f25aa0cc7e7453af
- research_state/backend_runs/2027-01-01/53100944503.1.json.gz: blob 93d3fcd8a4f3056eeec877d741360325c4431a36; SHA256 081941255cf16dc03555275ab7c183547d14a80b4daf7b6297ea59553c72b99b

## Separate fixed-form no-fit retrospective replay — 25 tests passed; byte-identical repeat
Already-authorized immutable challenger_form_fixed_v1, not original V4; no training, odds/ROI/drawdown or promotion. Original and observed-lock cohorts overlap; do not sum. Observed timestamp is not necessarily published pregame; separate strict receipt-published diagnostic below.
- original: 410 rows (+60 vs Dec31), UTC days 11; aggregate preserved in diagnostic JSON, no cross-sport model or promotion inferred.
- locked: 385 rows (+60 vs Dec31), UTC days 11; aggregate preserved in diagnostic JSON, no cross-sport model or promotion inferred.

|Sport|Observed-lock n|Champion acc/Brier/LL|Fixed form acc/Brier/LL|Original n|
|---|---:|---|---|---:|
|NBA|61|62.30% / 0.227767 / 0.646083|66.39% / 0.215809 / 0.616505|71|
|NHL|60|60.00% / 0.241316 / 0.675479|51.67% / 0.256556 / 0.705487|60|
|NFL|15|60.00% / 0.200987 / 0.569423|66.67% / 0.244244 / 0.684057|17|
|NCAAF|21|66.67% / 0.194466 / 0.572883|47.62% / 0.247733 / 0.686067|25|
|NCAAB|228|75.88% / 0.177252 / 0.525689|71.49% / 0.185780 / 0.548902|237|

NBA observed lock higher accuracy and lower Brier/LL; NBA original cohort lower accuracy, do not extrapolate. NHL inferior on observed and original; NFL accuracy only better observed but both losses worse. Ties half in fixed-form scoring. Separate per-sport diagnostics, no universal weight or new model.

## Independent first-receipt fixed-form replay — 6 new tests passed
Published first eligible forecast and later final from exact successful archive receipt proof. Hash-verified common ingestion only; independent standard-library immutable fixed-form scoring on recorded win-rate/counts. Provider original source features not fully certified; not official model competition. 24h embargo for prior H2H labels; no fit. Current per-sport advanced inputs not verified. Day-cluster bootstrap descriptive only (fixed form minus Champion; 2,000 draws).
- 201 verified archive receipts, matched labels 284, replayed 284, exclusions {}; source manifest SHA daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564, ingestion source dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1.

|Sport|n|Champion acc/Brier/LL|Fixed form acc/Brier/LL|95% day-bootstrap accuracy delta|
|---|---:|---|---|---|
|NBA|51|68.63% / 0.212046 / 0.613085|71.57% / 0.199038 / 0.580204|-6.33pp to +14.89pp|
|NHL|49|63.27% / 0.236045 / 0.664560|55.10% / 0.247787 / 0.687046|-18.92pp to +2.94pp|
|NFL|14|57.14% / 0.214225 / 0.600547|64.29% / 0.247580 / 0.690933|+0.00pp to +10.34pp|
|NCAAF|17|70.59% / 0.191989 / 0.570034|52.94% / 0.242980 / 0.678540|-38.89pp to +4.76pp|
|NCAAB|153|71.90% / 0.189488 / 0.552016|68.30% / 0.194692 / 0.566651|-8.29pp to +2.29pp|

Directional feature coverage separately by league; sign is not a probability and no Brier/LL is invented for the signs. Baseline losses and accuracy by same non-tied feature subset are in receipt_fixed_form_v1.0.json. H2H shrinkage uses minimum three prior verified finals 24h embargo and no sport mixing; no new weighting.

|Sport|Published n|Exact expanded context|H2H any/min3|last5 sign correct/n (Champion %)|last10 sign correct/n (Champion %)|rest sign correct/n (Champion %)|
|---|---:|---:|---:|---|---|---|
|NBA|51|51|5/0|31/37 (67.6%)|34/42 (66.7%)|25/41 (75.6%)|
|NHL|49|49|4/0|20/41 (65.9%)|24/41 (65.9%)|16/33 (66.7%)|
|NFL|14|14|0/0|7/10 (70.0%)|6/11 (63.6%)|7/10 (50.0%)|
|NCAAF|17|17|0/0|5/14 (78.6%)|7/15 (66.7%)|4/17 (70.6%)|
|NCAAB|153|153|0/0|73/115 (72.2%)|90/131 (72.5%)|72/149 (71.1%)|

Historical advanced feature audit:
- NBA: unverified and excluded, no new weight: opponent/pace-adjusted offense/defense, possessions, eFG, turnover rate, rebound rate, free-throw rate, lineup/minutes/injury availability
- NHL: unverified and excluded, no new weight: 5v5 xG for/against, shot quality/volume, confirmed/projected goalie, GSAx/save quality, PP/PK, travel
- NFL: unverified and excluded, no new weight: EPA/play, success rate, QB efficiency/availability, pressure/sacks, turnovers, explosive plays, special teams, weather
- NCAAF: unverified and excluded, no new weight: opponent-adjusted efficiency/EPA and success/explosiveness, schedule/conference strength, QB/roster availability, bowl transfers/opt-outs, coaching
- NCAAB: unverified and excluded, no new weight: opponent-adjusted offense/defense, eFG, turnover rate, offensive rebounding rate, free-throw rate, tempo, opponent tier, roster availability

## Separate prospective v1 and legacy v2 capture grading — 15 tests passed
V1 immutable two-event capture both graded unchanged (NBA miss, NHL win); Champion and form 50% each, form worse Brier .370114 vs .269944 and LL .949523 vs .734091. Legacy v2 137 graded unchanged, 1 pending NCAAB 401922289, 2 excluded NCAAB 401911067/401921196 ambiguous/changed identity. Accuracy 71.53%, four ties half, Brier .193792 LL .564534 ECE .169100; no paired Champion/market or proven v2 source. No pooling overlapping captures, no private ledger, no source-capture bytes republished.

|Sport|Legacy graded|Accuracy|
|---|---:|---:|
|NBA|25|70.00%|
|NHL|25|52.00%|
|NFL|10|70.00%|
|NCAAF|5|20.00%|
|NCAAB|72|82.64%|

## Current five-sport feature coverage and no-fit retrospective H2H/recency proxy — 7 tests passed
Current snapshots not historical pregame proof. Rest start-to-start gap not confirmed recovery; venue/form present ≠ verified lineup/goalie. No name guessing.

|Sport|Current rows|Form/rest both|Form/rest/venue both|Missing final IDs|Summary / injury groups|
|---|---:|---:|---:|---:|---:|
|NBA|24|24|24|52/123|0/0|
|NHL|24|24|24|43/103|0/0|
|NFL|14|14|14|16/33|14/14|
|NCAAF|7|7|6|9/35|7/0|
|NCAAB|182|176|172|302/613|0/0|

Original previously saved H2H/recency proxy weights (20% form,10% H2H) illustrative only and unchanged; final-start proxy 24h, NOT source timestamp proof. No new weights proposed.
- NBA: paired 53; form 19; H2H 5; Champion 67.92% / 0.213168 / 0.615321; form 67.92% / 0.213346 / 0.616126; H2H 67.92% / 0.212899 / 0.614734; both 67.92% / 0.213142 / 0.615697; changed calls {'form20': 2, 'h2h10': 0, 'both': 2}; no evidence of sustained superiority.
- NHL: paired 49; form 6; H2H 4; Champion 63.27% / 0.236045 / 0.664560; form 65.31% / 0.235710 / 0.663887; H2H 65.31% / 0.235686 / 0.663840; both 65.31% / 0.235346 / 0.663156; changed calls {'form20': 1, 'h2h10': 1, 'both': 1}; no evidence of sustained superiority.

## Actual commands and hashes — 53 tests passed
Scoped fetches (GET only), successful log connector verification, regression executable and independent receipt research.
    python fetch_inventory.py
    python fetch_fresh_jobs.py
    python verify_pins_and_sources.py
    ./execute_diagnostics.sh  # contains exact pinned hash CLI, 25+15+7 tests, compare repeat, gate exit2
    python receipt_fixed_form.py --self-test
    python receipt_fixed_form.py --manifest ../agent06/feedback_manifest_2027-01-01.json --manifest-sha256 daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564 --cache ../agent06/archive_cache --as-of 2027-01-01T07:08:19+00:00 --output receipt_fixed_form_v1.0.json
    python build_role05_report.py

No historical re-sweep; only three fresh backend logs and one fresh V4 window job. Exact code/input/output SHA256:
- agent05_form_challenger.py: 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46
- agent05_form_manifest.json: 17afbd1d79cecdc71618cd822139300c0e53951bea638c06166152ddda8d9915
- test_agent05_form_challenger.py: f7c54ffbb5339485294b08341ad01f3b4b8c5f7d100b289f5f04d126bff0441a
- agent05_prospective_capture.py: 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb
- capture_20261227T172756Z.json: efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1
- check_frozen_challenger.py: 12a47ad483b34c870b570ecf25d5aa8408f775937a8a0e4c9328d764d50d1a68
- OmniQuant_Matchup_Feature_Audit.py: 43e643572e89fb41f4584374b1d8b314aa897bce33e79c0e126c37b9b181a106
- inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json: 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015
- fixed_form_diagnostic_v1.0.json: de0bb22832810056f74d467dc6d11e4a8b6998df7541448bf4684cfe3eac3858
- prospective_v1_grade_v1.0.json: b08294517c5b8e7aecc64344e21337c7051d7ac3f894560f04be290e0b7bfaf6
- legacy_v2_grade_v1.0.json: 87e8ecd72d7ecd58435ebe3c19c5a569af0888d7726313651e67a28fd4ff0195
- matchup_diagnostic_v1.0.json: 7e76985ca328df4c2910f92fe71a290097dad49badc2bf34e8030bd83d965898
- fresh_v4_log_evidence.json: f016465be20e02312ad0e69449866370f951ad8a1950e3c2195d25db24d71acf
- incremental_inventory_v1.0.json: dab370a58f7dff7ee9fc5b03c29f9048ee1d47ed2c1a0f1513fc7b61ac2be937
- gate_output.json: e77ab5918111ba55281e89845b3c3b8b093527f58a4c109089fd53a712d41d48
- fixed_form_tests.txt: 6faec1f8a8812636fec4cbd573061631900d2ec89802b5f2bc446361bfe02e31
- prospective_tests.txt: c473ddb204107a0918fd64011eaaf6f3ef27faa10d08914af2532ebe8c92ac10
- matchup_tests.txt: fe90d168dc1b047673acbe118c8ddc1dcb952b4c5fe0807431d644ccfcf76ef4
- receipt_fixed_form.py: f54a2f7521cb97ca5fa8621eb7b98261c90d1898f73b4edc5d762cfa99b41282
- receipt_fixed_form_v1.0.json: e1e5a5571917034667a97a73b9183846bdb4fad2e82ff74fdde2b2d8dc0a7291
- receipt_fixed_form_tests.txt: dcaf4806880c881d6237f8e71cb0d5365be98c4e4cb178de284dbb655e72e33a
- execute_diagnostics.sh: 0448d0843add28050c45a8ec035740a30338b734a0c3ab6aea84f63e18234632
- source_proof.json: 5eade8a763e5255df1798d671676e6c089c899de9353c5bf2971b69b5e3a8551
- fetch_inventory.py: fde75261260403acddb536550caa3ef0b055a3d87f8cec1ecc5d85503316e69c
- fetch_fresh_jobs.py: bc61326ace8f1669dde3381da47c97399e5144baec3b8d4f32f1195d5c9e0509
- verify_pins_and_sources.py: 3dc76566c4d875bfa12133de674900a82f40af8c43088d9cb073bda12bd9f225

## Punch-out IDs / Agent08 handoff
- 05.01: BLOCKED original frozen artifact not recovered; existence elsewhere unknown
- 05.02: BLOCKED original bundle SHA unknown; cache version is not byte SHA
- 05.03: BLOCKED original and replacement training-data cutoff unverified
- 05.04: BLOCKED original bundle unavailable; Dec28 replacement restores only in backend, byte access unavailable to this role
- 05.05: BLOCKED original/exact replacement; separate research test suites passed
- 05.06: BLOCKED exact original/replacement replay; separate fixed-form retrospective and receipt-published diagnostic executed
- 05.07: BLOCKED strict timestamped walk-forward inputs for original frozen model missing
- 05.08: BLOCKED original training/feature lineage and leakage certification; independent receipt/time/identity controls exercised in separate diagnostics
- 05.09: PARTIAL 109 unchanged replacement log-only pairs plus no-fit research metrics; official null
- 05.10: PARTIAL local independently executed handoff ready; remote versioned append/readback by coordinator pending

Actionable blocker: original frozen package bytes and immutable source/cutoff metadata must first be delivered/recovered, plus timestamped historical features and matching odds/settlement. Availability ETA unknown; hash verification and eligible replay next authorized session upon access. New replacement bytes and fresh verified package also unavailable; no exact out-of-training test, no stale trial routing. For advanced metrics verify time and identity of actual sport-specific sources, then independently test same-game league models and ablation; not estimated values or guessed player/goaltender availability. Do not infer completed register counts from historical labels. Keep Champion and historical artifacts unchanged. Report publication/readback owned by coordinator.
