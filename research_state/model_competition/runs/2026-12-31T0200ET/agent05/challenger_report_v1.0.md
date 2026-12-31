# Agent 05 independent Challenger report — 2026-12-31 v1.0
Assignment: original frozen Challenger read-only recovery and eligible replay; separate authorized fixed-form, legacy, and NBA/NHL non-fitting diagnostics. No training, deployment, paid calls, private ledger or wagers. Dec31 authorized window.
Pinned main fbdbf1f8b089e9b533d50e03098f507f620d914b; independently verified SHA256 and Git blob hashes:
- public/outcome_predictions.json: blob 4695ba36f0b4ed70c0d101fe4558af28982fc3ff; SHA256 7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842; 5905093 bytes
- public/historical_results.json: blob db2473ad2f8745bfd16feac962664f7290bb4627; SHA256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922; 784379 bytes
- models.zip: blob 3e2fc6142bf899b62d6f4d11f18c544c2d825815; SHA256 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338; 745788 bytes
- public/expanded_stats.json: blob a637a6453a4957d5cbf7a897f000cdede4038681; SHA256 1d34a5f033d07d094b39e6435f9e945808d3e2756e8189b4b8ba6b64cb5556d7; 426332 bytes

## Original frozen: BLOCKED
No original bundle/hash/training cutoff or strict timestamped feature archive accessible. Original existence elsewhere unknown (not proof of destruction). Scoped public GitHub GET inventory succeeded; original model bytes not accessible. Strict pairs 0, all six metrics null, no score or promotion. Gate exited 2; 109 prior log-only replacement pairs versus zero strict evidence explains false prior consistency indicator. No private ledger read. Since Dec30 no new matching artifact: one Dec28 cache id12849107581, key omniquant-v4-trained-2026-12-28, 635328 bytes, accessed Dec31 06:46:35Z; separate audit cache12849075850. Cache version is not a byte hash. No release, only audit artifact18023023077 (scorecard, not model). Fresh V4 workflow run52753252182, window job163275240419: 2026-12-30T12:48:37.4000166Z Outside approved overnight window; training deferred. Train and verify skipped; green gate not training. No old sweep.

## Separate replacement (Dec28 package, logged only)
Prior verified run52229515327/job161514448137 trained 2026-12-28T05:13:03.955842Z with Torch; NBA483/NHL623/NFL228/NCAAF92/NCAAB1774 training games. Contents SHA/cutoff unverified, no strict eligible OOS scoring independent of logs. Source adaptive_v4.py unchanged at SHA256 927fb87fc8baf931a27457c5dc86b79f3e089a1e6a4f01fd1cf2935696a4d99f: MAX_AGE=48h, expired Dec30 05:13:03.955842Z. Restore does not renew age. Fresh backend logs show same replacement and audit cache restored; no selected V4. Cumulative log cohorts, not independent increments:
- run 52907239483/job 163795869083 @ 2026-12-31T05:17:38.588636+00:00: 256 ledger rows, 109 pairs, 0 selected.
- run 52912597876/job 163813378829 @ 2026-12-31T06:02:51.299921+00:00: 256 ledger rows, 109 pairs, 0 selected.
- run 52918215689/job 163831792143 @ 2026-12-31T06:47:32.106088+00:00: 256 ledger rows, 109 pairs, 0 selected.

|Sport|Pairs|Champion accuracy/Brier/log loss|Dec28 replacement accuracy/Brier/log loss|
|---|---:|---|---|
|NBA|13|76.92% / 0.185287 / 0.556603|69.23% / 0.201044 / 0.584945|
|NHL|18|61.11% / 0.237676 / 0.667791|55.56% / 0.305073 / 0.823173|
|NFL|1|100.00% / 0.008807 / 0.098546|100.00% / 0.086204 / 0.347581|
|NCAAF|5|60.00% / 0.228185 / 0.648015|40.00% / 0.309087 / 0.823239|
|NCAAB|72|83.33% / 0.123197 / 0.389371|81.94% / 0.109113 / 0.352247|

109 pairs unchanged from Dec30; all CIs null, calibrated n=0, KEEP_CHAMPION. NBA/NHL worse in all three metrics. No strict ROI/drawdown, promotion, or exact replacement replay. Dec28 retrospective NBA170/NHL181 holdouts were candidate methods, not exact restored package.
Read-only routing check: tracked v4_promotion.json absent; run_backend.py routes only when reviewed approval path exists, code then requires matching review, passing cohort gate and fresh paired candidate, else falls back. No evidence of activated separate owner-trial router on pinned main; 0 actual V4 selections. Current public export 256 forecasts (NBA25/NHL27/NFL3/NCAAF11/NCAAB190) all v1.6_raw; 14 NCAAB unavailable. All TRACK_ONLY. Owner NBA/NHL only research trial still requires fresh verified package and separate research channel; no official promotion.
Latest job publication proof: 2026-12-31T06:47:43.2924003Z VERIFIED_DURABLE_RESEARCH_RECEIPT fbdbf1f8b089e9b533d50e03098f507f620d914b research_state/backend_runs/2026-12-31/52918215689.1.json
- receipt proof research_state/backend_runs/2026-12-31/52918215689.1.json: blob 78d6ed1abd56767829403d0e4c8f142da9036666; SHA256 98af6baa68d6e35e498b5da9e251163017696e65dcec93d3cfe27fd534d6631a
- receipt proof research_state/backend_runs/2026-12-31/52918215689.1.json.gz: blob 7efdb5ec738a5de20468247d7d6c0a0b9fe5ba5b; SHA256 b9d9c8abb651136da9f4da97d4320cb7471b89a249186266875f6f6297cc87c4

## Separate no-fit fixed-form replay (25 tests passed; repeated byte-identical)
Retrospective original and observed-lock cohorts overlap; do not sum. Not strict PIT, no ROI/drawdown. Accuracy ties half; no model change.
- original: n=350 (+56 vs Dec30); Champion 71.14% / 0.190827 / 0.557057 / ECE 0.075600; fixed form 69.00% / 0.203040 / 0.589340 / ECE 0.128149. UTC days 2026-12-22–31.
- locked: n=325 (+56 vs Dec30); Champion 71.38% / 0.190839 / 0.556759 / ECE 0.089156; fixed form 67.85% / 0.205255 / 0.592780 / ECE 0.142826. UTC days 2026-12-22–31.

|Sport|Observed-lock n|Champion accuracy/Brier/LL|Form accuracy/Brier/LL|Original n|
|---|---:|---|---|---:|
|NBA|52|61.54% / 0.234959 / 0.661397|65.38% / 0.229261 / 0.646954|62|
|NHL|52|55.77% / 0.248530 / 0.690229|51.92% / 0.260090 / 0.713602|52|
|NFL|14|57.14% / 0.214970 / 0.604737|64.29% / 0.256090 / 0.709453|16|
|NCAAF|17|64.71% / 0.202694 / 0.590440|47.06% / 0.251630 / 0.694869|21|
|NCAAB|190|80.00% / 0.160137 / 0.485044|75.00% / 0.175782 / 0.527155|199|

NBA observed-lock fixed form improves accuracy and losses on 52 games; original cohort 62 has lower accuracy and better probability losses. NHL not improved; small samples and no strict timing prevent certification.

## Separate prospective capture/legacy grading (15 tests passed)
V1 two-event capture both graded unchanged (NBA miss, NHL win); Champion and form 50% each, form worse Brier .370114 vs .269944 and LL .949523 vs .734091. Legacy v2 137 graded unchanged, 1 pending NCAAB 401922289, 2 excluded NCAAB 401911067 and 401921196 due to final identity ambiguous/changed. Legacy accuracy 71.53%, four ties half, Brier .193792 LL .564534 ECE .169100; no paired Champion/market or exact v2 source proof. Never pool overlapping versions.

|Sport|Legacy graded|Accuracy|
|---|---:|---:|
|NBA|25|70.00%|
|NHL|25|52.00%|
|NFL|10|70.00%|
|NCAAF|5|20.00%|
|NCAAB|72|82.64%|

## Independent sport feature coverage and no-fit H2H/recency proxy (7 tests passed)
Current snapshots not historical pregame proof. No name guessing; strict advanced feature evidence not verified.

| Sport | Current rows | Both form/rest | Both form/rest/venue | Missing final IDs | Summary/injury-group |
|---|---:|---:|---:|---:|---:|
|NBA|25|25|25|52/114|0/0|
|NHL|27|27|27|43/95|0/0|
|NFL|3|3|3|16/32|3/3|
|NCAAF|11|11|9|9/31|11/0|
|NCAAB|204|193|188|302/566|0/0|

Zero confirmed lineups across current 270; 52 NBA/NHL all schedule-only, no summaries or injury groups. Current season/form/rest/venue fields do not prove archived pregame data. audit_advanced.py has independent sport metrics and ratings, timestamped team/event/start requirement and observation in 24h before cutoff; no accessible strict advanced evidence. Five independent feature schemas/versions/validation gates should remain separate: NBA pace/efficiency/four factors/lineups; NHL xG/shot/goalie/special teams; NFL EPA/QB/pressure/turnovers/weather; NCAAF opponent-adjusted efficiency/conference/QB/optouts; NCAAB efficiency/four factors/tempo/tier/roster. Unverified fields no imputation from names/history, no shared coefficients, no new fits. Example final-start proxy illustrative 20% recency/10% shrunk H2H rerun on changed rows (not deployed):
- NBA: paired 44; both sides form 10; H2H 4; Champion 68.18% / 0.218681 / 0.627127; form 68.18% / 0.219235 / 0.628304; H2H 68.18% / 0.218539 / 0.626822; both 68.18% / 0.219159 / 0.628144.
- NHL: paired 41; both sides form 1; H2H 3; Champion 58.54% / 0.244166 / 0.681137; form 58.54% / 0.244471 / 0.681749; H2H 60.98% / 0.243860 / 0.680525; both 58.54% / 0.244159 / 0.681123.

No statistically defensible added feature benefit; tiny actual coverage, final-start proxy only. Prioritize timestamped source archive and verified stable team IDs, then per-sport ablation on same games (no arbitrary production weights).

## Executed commands (47 passing tests; no failures)
    python check_frozen_challenger.py --bundle recovered/v4_models/bundle.joblib --manifest recovered/v4_models/manifest.json --ledger recovered/backend_state/v4_ledger.json --evidence ../../dec30/agent05/challenger_report_v1.0.json # exit 2; local path absent; no private ledger read
    python -m unittest discover -s . -p 'test_agent05_form_challenger.py' -v
    python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842 --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 > fixed_form_diagnostic_v1.0.json
    python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842 --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 > inputs/fixed_form_repeat.json # repeated result, already compared byte-for-byte
    python agent05_prospective_capture.py test
    python agent05_prospective_capture.py grade --capture capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals ../inputs/historical_results.json --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 --source-commit fbdbf1f8b089e9b533d50e03098f507f620d914b --output prospective_v1_grade_v1.0.json
    python agent05_prospective_capture.py grade --capture inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals ../inputs/historical_results.json --finals-sha256 cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 --source-commit fbdbf1f8b089e9b533d50e03098f507f620d914b --output legacy_v2_grade_v1.0.json
    python OmniQuant_Matchup_Feature_Audit.py --self-test
    python OmniQuant_Matchup_Feature_Audit.py --outcomes ../inputs/outcome_predictions.json --history ../inputs/historical_results.json --output matchup_diagnostic_v1.0.json > matchup_summary.json
    python build_role05_report.py

Scoped GitHub GET actions/cache prefix metadata, V4 workflow runs and job listing, artifacts/releases, and backend job log retrieval (stored evidence). No remote write. SHA256 proof:
- agent05_form_challenger.py: 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46
- agent05_form_manifest.json: 17afbd1d79cecdc71618cd822139300c0e53951bea638c06166152ddda8d9915
- test_agent05_form_challenger.py: f7c54ffbb5339485294b08341ad01f3b4b8c5f7d100b289f5f04d126bff0441a
- agent05_prospective_capture.py: 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb
- capture_20261227T172756Z.json: efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1
- check_frozen_challenger.py: 12a47ad483b34c870b570ecf25d5aa8408f775937a8a0e4c9328d764d50d1a68
- OmniQuant_Matchup_Feature_Audit.py: 43e643572e89fb41f4584374b1d8b314aa897bce33e79c0e126c37b9b181a106
- inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json: 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015
- fixed_form_diagnostic_v1.0.json: e14852aefc32d4f11eedb77efa609c2f2646be59433011783df887a02457de58
- prospective_v1_grade_v1.0.json: a4d405f2cd1c023749d0e169c6f72ca69692e4ae909996a12706f8e213cda677
- legacy_v2_grade_v1.0.json: 68c8846593b0523069b2458c741af146972b63ff05b84ceed50adddb6dd2eaad
- matchup_diagnostic_v1.0.json: 213bb5aedc69f6b6ade06d0badcf4502aa18ddb625e73cbcc6c7973bd273685a
- fresh_v4_log_evidence.json: 0463f71326979d1145f7181366474e4045a31b541a82d07369bf2e41b396ad46
- incremental_inventory_v1.0.json: 5581562d2bdeb5cfd61b6d729a257e093dd79823f17475cdde5254d4347d302b
- gate_output.json: e77ab5918111ba55281e89845b3c3b8b093527f58a4c109089fd53a712d41d48
- fixed_form_tests.txt: 02e9a6902efb4c76d2d8255f4840037eab95dba326c4bf22638363e08695025f
- prospective_tests.txt: e6dee74e566e81b10cbf1c73dafe8da4f54845aabdef5f04308a40410e7bb09b
- matchup_tests.txt: 8d8923fd46292ba0d6d700da4e932ca237f2fbcc771d58d97adeda81ec9aac25

## Punch-out IDs / handoff
- 05.01: BLOCKED original frozen artifact not recovered; existence elsewhere unknown
- 05.02: BLOCKED original bundle SHA unknown; cache version is not byte SHA
- 05.03: BLOCKED original and replacement training-data cutoff unverified
- 05.04: BLOCKED original bundle unavailable; Dec28 replacement restores in backend, not accessible as bytes to this agent
- 05.05: BLOCKED original/exact replacement; separate research test suite passed
- 05.06: BLOCKED exact original/replacement replay; separate research fixed-form retrospective replay executed
- 05.07: BLOCKED strict timestamped walk-forward inputs missing
- 05.08: BLOCKED original strict leakage certification; no-fit diagnostics performed independent date/identity/lock controls
- 05.09: PARTIAL 109 unchanged replacement log pairs, separate research metrics; official null
- 05.10: PARTIAL this handoff ready; remote versioned append/readback by coordinator pending

No defensible availability ETA for external bundle/cutoff/archive, no retraining. When recovered, hash/cutoff verification and eligible replay next authorized session. Keep original official Challenger competition blocked. Separate trial only fresh verified package. Agent07 independent validation and Agent08 remote versioned append/readback remain outside this role’s local report.
