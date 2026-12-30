# Agent 05 independent Challenger report — 2026-12-30 v1.0
**Assignment:** Recover genuine original frozen Challenger read-only and replay if eligible; separately execute fixed form and legacy grading and replacement NBA/NHL assessment. No training, production changes, paid calls, wagers or private ledger.
Pinned main 6a056096234fe68b71b5751d2357ac0a84aac8d4. Independently verified all source Git blobs and SHA-256:
- public/outcome_predictions.json: blob 33839862c34712b305293aa7d9353d6085405afc, SHA-256 cc25bf643e61045f7f73e58000540ab86defe23cfce7984ffa859e16207e6d15
- public/historical_results.json: blob 04c5f66558380663792f2a152c7278442df797ff, SHA-256 3149303202b0a8fc1230e682f7b36e7bf6cfa0f4873c7225c90da20b3b842271
- models.zip: blob 3e2fc6142bf899b62d6f4d11f18c544c2d825815, SHA-256 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338
- public/expanded_stats.json: blob f143b3f3cdaee64cf9acb0235aa31e8cf4d9f63c, SHA-256 a063b6a752fa34d0f9e318fad360b589f97d4753d79e8241142ae0632b0e20c6

## Original frozen competition — BLOCKED, access distinct from nonexistence
Original bundle bytes/hash/cutoff and timestamped pregame archive unverified; original existence elsewhere unknown. Strict matched games 0; all official paired metrics null; no score and no promotion. Scoped GET cache metadata accessible; no fresh original model evidence. Only Dec28 replacement cache id12849107581 (635328 bytes; created 2026-12-28 05:13:29Z; last accessed Dec30 06:31:48Z) and separate audit cache id12849075850. No model artifact or release; old audit artifact18023023077 is not a package. Cache version metadata is not hash. New V4 run52530962867 time-gate job162524036602 at Dec29 13:29:37Z skipped train/verify. No broad old sweep.

## Separate Dec28 fitted replacement — logged research only
Prior verified training run52229515327/job161514448137 trained at 2026-12-28T05:13:03.955842Z via python adaptive_v4.py --torch on NBA483, NHL623, NFL228, NCAAF92, NCAAB1774 games. Separate package contains Torch, not original. Package bytes/content hash/per-sport latest cutoff unavailable; no exact eligible historical offline scoring; 0 strict replay games evidenced. Source pinned adaptive_v4.py SHA 927fb87fc8baf931a27457c5dc86b79f3e089a1e6a4f01fd1cf2935696a4d99f defines MAX_AGE=48h; expired Dec30 05:13:03.955842Z; restore does not renew age. Cumulative backend log counts (not independent increments):
- Run 52630352870/job 162866838727 @ 2026-12-29T22:48:32.913009+00:00: rows 188, pairs 34, production selected 0.
- Run 52683326040/job 163042436103 @ 2026-12-30T05:02:12.984541+00:00: rows 199, pairs 98, production selected 0.
- Run 52689247504/job 163061784006 @ 2026-12-30T05:47:09.287589+00:00: rows 199, pairs 107, production selected 0.
- Run 52695243822/job 163081374953 @ 2026-12-30T06:33:20.198374+00:00: rows 199, pairs 109, production selected 0.

|Sport|Paired|Champion accuracy/Brier/log loss|Dec28 replacement accuracy/Brier/log loss|
|---|---:|---|---|
| NBA | 13 | 76.92% / 0.185287 / 0.556603 | 69.23% / 0.201044 / 0.584945 |
| NHL | 18 | 61.11% / 0.237676 / 0.667791 | 55.56% / 0.305073 / 0.823173 |
| NFL | 1 | 100.00% / 0.008807 / 0.098546 | 100.00% / 0.086204 / 0.347581 |
| NCAAF | 5 | 60.00% / 0.228185 / 0.648015 | 40.00% / 0.309087 / 0.823239 |
| NCAAB | 72 | 83.33% / 0.123197 / 0.389371 | 81.94% / 0.109113 / 0.352247 |

Latest 109 pairs, all CIs null, calibrated sample zero, KEEP_CHAMPION and no eligible review. NBA/NHL replacement worse on all three metrics; no certification or strict ROI/drawdown. Latest public export 146 v1.6_raw forecasts NBA21 NHL18 NFL1 NCAAF10 NCAAB96; 15 NCAAB unavailable. No replacement selected. Stale replaced model cannot be routed, owner NBA/NHL TRACK_ONLY trial needs fresh verified package. Dec28 retrospective holdout NBA170 NHL181 candidates were not exact replacement. Latest job proof: 2026-12-30T06:33:31.1377829Z VERIFIED_DURABLE_RESEARCH_RECEIPT 6a056096234fe68b71b5751d2357ac0a84aac8d4 research_state/backend_runs/2026-12-30/52695243822.1.json. Receipt blob 1d5961a05586532ca8d1069b59a7e768fbb5ceed SHA c556a789dc6ba7547b651e9e09b88563564a75062911831c2b7bb86595e411d7. Snapshot SHA 2cb2ba390591866f6270429fbeff2a7430516e5a9897ca788595c8f385a12b8c.

## Separate fixed-form no-fit replay
25/25 tests; reran twice with byte-identical result. Original n294 (+81) form70.58% vs Champ71.43%, Brier .197267/.182976, LL .575629/.537449, ECE .129514/.085998. Observed lock n269 (+81) form68.96% vs Champ71.38%, Brier .200362/.183668, LL .580592/.538354, ECE .152737/.107741. Cohorts overlap, never sum. Ties half. No strict point-in-time claim.

|Sport|Observed-lock n|Champion accuracy/Brier/LL|Fixed-form accuracy/Brier/LL|Original n|
|---|---:|---|---|---:|
|NBA|46|58.70% / 0.241098 / 0.673861|65.22% / 0.230475 / 0.650088|56|
|NHL|47|53.19% / 0.249284 / 0.691741|48.94% / 0.264137 / 0.720878|47|
|NFL|14|57.14% / 0.214970 / 0.604737|64.29% / 0.256090 / 0.709453|16|
|NCAAF|14|57.14% / 0.223876 / 0.634766|39.29% / 0.274483 / 0.743803|18|
|NCAAB|148|83.78% / 0.138217 / 0.432127|79.73% / 0.158467 / 0.486813|157|

NBA form diagnostic improves observed-lock accuracy and probability loss on 46 games only, not enough for certification; NHL worse.

## Separate capture and legacy grading (15 tests passed)
Two-event v1 capture both graded (NBA miss, NHL win); form and Champion 50% each. Brier .370114/.269944, LL .949523/.734091. Legacy v2: 137 graded (+81), 2 pending NCAAB 401922289/401911067, 1 excluded NCAAB 401921196 final identity conflict; 71.53%, 4 ties half, Brier .193792, LL .564534, ECE .169100. No paired Champ/market or exact v2 source proof. Never pool overlapping captures.

| Sport | Legacy graded | Accuracy |
|---|---:|---:|
|NBA|25|70.00%|
|NHL|25|52.00%|
|NFL|10|70.00%|
|NCAAF|5|20.00%|
|NCAAB|72|82.64%|

## Sport feature coverage and no-fit proxy (7 tests passed)
Current last5/10/rest/venue complete NBA21/NHL18/NFL1; NCAAF10 form/rest, home win_pct9 away10; NCAAB111 rows, form/rest102, home96/away102. Not historical pregame proof. Missing reliable IDs NBA52/108 finals, NHL43/90, NFL16/32, NCAAF9/28, NCAAB302/515. No name guessing. audit_advanced.py source proof in inventory. Requires exact team/event/start with evidence observed in prior 24h at cutoff. No strict timed archive for league-specific efficiency, xG/goalies, EPA/QB, roster, four factors, injury, etc. Independent feature schemas, versions/calibration and ablations necessary for all 5 leagues. No pooled fit or arbitrary production weight. Reran prior illustrative fixed 20% recent form/10% H2H independently on changed NBA/NHL data: NBA38 both 25 correct, only 6 both sides form, 2 H2H; Brier .223543→.222068 LL .636803→.633920. NHL36 Champ20/H2H21, only 3 H2H and 1 form; combined still20, Brier .244537→.244545 LL .681832→.681847. Tiny coverage and final-start proxy, no strict proof.

## Executed commands and test counts
47 passed =25+15+7, 0 failures. Commands from dec30/agent05:
    python check_frozen_challenger.py --bundle recovered/v4_models/bundle.joblib --manifest recovered/v4_models/manifest.json --ledger recovered/backend_state/v4_ledger.json --evidence ../../dec29/agent05/challenger_report_v1.0.json # exit 2, absent local paths; no private ledger access
    python -m unittest discover -s . -p 'test_agent05_form_challenger.py' -v
    python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 cc25bf643e61045f7f73e58000540ab86defe23cfce7984ffa859e16207e6d15 --finals-sha256 3149303202b0a8fc1230e682f7b36e7bf6cfa0f4873c7225c90da20b3b842271 > fixed_form_diagnostic_v1.0.json
    python agent05_prospective_capture.py test
    python agent05_prospective_capture.py grade --capture capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals ../inputs/historical_results.json --finals-sha256 3149303202b0a8fc1230e682f7b36e7bf6cfa0f4873c7225c90da20b3b842271 --source-commit 6a056096234fe68b71b5751d2357ac0a84aac8d4 --output prospective_v1_grade_v1.0.json
    python agent05_prospective_capture.py grade --capture inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals ../inputs/historical_results.json --finals-sha256 3149303202b0a8fc1230e682f7b36e7bf6cfa0f4873c7225c90da20b3b842271 --source-commit 6a056096234fe68b71b5751d2357ac0a84aac8d4 --output legacy_v2_grade_v1.0.json
    python OmniQuant_Matchup_Feature_Audit.py --self-test
    python OmniQuant_Matchup_Feature_Audit.py --outcomes ../inputs/outcome_predictions.json --history ../inputs/historical_results.json --output matchup_diagnostic_v1.0.json > matchup_summary.json

Gate prior_report_consistent false because old gate assumed all previous observed pairs zero; 28 log-only pairs excluded and official strict count zero. Gate unchanged.

SHA256 proof:
- agent05_form_challenger.py: 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46
- agent05_form_manifest.json: 17afbd1d79cecdc71618cd822139300c0e53951bea638c06166152ddda8d9915
- test_agent05_form_challenger.py: f7c54ffbb5339485294b08341ad01f3b4b8c5f7d100b289f5f04d126bff0441a
- agent05_prospective_capture.py: 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb
- capture_20261227T172756Z.json: efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1
- check_frozen_challenger.py: 12a47ad483b34c870b570ecf25d5aa8408f775937a8a0e4c9328d764d50d1a68
- OmniQuant_Matchup_Feature_Audit.py: 43e643572e89fb41f4584374b1d8b314aa897bce33e79c0e126c37b9b181a106
- inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json: 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015
- fixed_form_diagnostic_v1.0.json: 503976f5c1fb6f89838f42da5f2d3dacd62a076b1e43bab89b4170f97ba067d9
- prospective_v1_grade_v1.0.json: 0daa3eec0e813aef8e8c4c0ace5ba58476b6ef94350d03242f71e1b0dec46e25
- legacy_v2_grade_v1.0.json: 602e7102aad09e2e9580179499ae13dec4bea6932c9b19b1de8a8037e5cd4faf
- matchup_diagnostic_v1.0.json: fc14931b0a5d53c95d300bc7d39e6b7f98364185e4f35a461d813fc07d46db0e
- fresh_v4_log_evidence.json: c90b2da6677fd87feb25e73f2facaf42c62ef34ee271721f0997b20eea84837c
- incremental_inventory_v1.0.json: 6a397c4fc2b031fb9d85648c697d817daba0451e925ba3d80d30761e56cd99a9
- gate_output.json: ab79a4c48d3a808d378faf182d9f05aee4f8ed60b6b6854d03fc6fbce9dc5ff4
- fixed_form_tests.txt: 5da9a860478e5aeeb764284d9b23529ef3d019c350dfc2a72c092bd963b58d94
- prospective_tests.txt: 22b3a314b29d5287299f3c10ef964e47b98a092c07383ba1b486495a4ba8308c
- matchup_tests.txt: fe90d168dc1b047673acbe118c8ddc1dcb952b4c5fe0807431d644ccfcf76ef4

## Punch-out and actionable blockers
- 05.01: BLOCKED original frozen artifact not recovered; existence elsewhere unknown
- 05.02: BLOCKED original bundle SHA unknown; cache version is not content hash
- 05.03: BLOCKED original and replacement cutoff unverified
- 05.04: BLOCKED cache metadata accessible, bytes unavailable; replacement restores in backend only
- 05.05: BLOCKED original/exact replacement; separate fixed-form and capture tests passed
- 05.06: BLOCKED exact package replay; separate fixed no-fit retrospective replay completed
- 05.07: BLOCKED strict walk-forward rows and archive unavailable
- 05.08: BLOCKED strict leakage certification; ID/lock checks and proxy embargo executed
- 05.09: PARTIAL 109 separate replacement log pairs, fixed/capture/legacy metrics; original null
- 05.10: PARTIAL handoff ready, remote append/readback by root pending

Package/cutoff and pregame archive recovery have no defensible availability ETA. On receipt, hash/cutoff verify and execute eligible replay next approved session. No training. Keep official Champion unchanged; separate NBA/NHL owner trial only fresh verified TRACK_ONLY package. Agent07/08 handoff by root append/readback, not certified here.
