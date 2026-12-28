# Agent 07 — independently executed Dec 28 competition validation v1.0

**Assignment:** independently verify frozen-model evidence and maintained protocol/scorecard; rerun role 05's separate fixed-form diagnostic and captured versions, and role 06's separately authorized supervised-feedback research. Actual separate agent execution in the 02:00–03:00 ET window. No repository writes directly by this agent, workflow dispatch, trained-model changes, private ledger, wager execution, paid services, promotion, or deployment.

**Decision: retain Champion v1.6_raw; original frozen Challenger is NOT COMPARABLE.** New V4 cache infrastructure works, but it contains a fresh Torch-enabled training run, not the original frozen artifact. All six official metrics for both models remain null, strict common games 0, qualified blocks 0. This is not a finding that the incumbent is statistically superior. Separate fixed-form and supervised-feedback outputs are excluded from the official competition.

## 1. Independently verified immutable sources

Pinned main `27fcd014fed067188635e8a7f5f2aa0bf30d09c6` and previous report branch readback `85d57883c579fc0f7a6e80cda0afbeb02807f004`. Compared exact local bytes with remote Git blob SHA and independently computed SHA-256.

| Input | Git blob SHA-1 | SHA-256 |
|---|---|---|
| public/outcome_predictions.json | 075b4563ec1099a25cabceb91551388e7743df29 | b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362 |
| public/historical_results.json | 51c3c41acde5ad942738b4ebe6f955f837eaa6d2 | eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 |
| models.zip | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 |
| backend receipt 52242086898.1.json | 6062386c21f58f6990d5a7a1d55eefb333627e00 | 2e453a0d7ea2d31beba30bbdf427916daba9413e6433c12be47c1622b56e5ed2 |
| receipt snapshot .json.gz | ad35a3249be227c9c51309389e69a99dbe52dcca | 4efb2dcf1202dc03716051ad5fdef266d0cf6c86ecc21a27a23c5551c3c15f99 |

Exact backend proof read independently from actual successful job 161553652117 at 06:47:36.0019096Z, recording commit and receipt path. Raw remote receipt/gzip independently fetched and matched byte-for-byte against both blob IDs and receipt SHA. The receipt proves particular remote archive publication, not original feature availability, all previous lock timestamps or full training provenance.

Protocol v1.0 registered commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316, blob 064417a531ca8278b98e297b197063fc099723d6; previous immutable Dec27 cumulative blob f9f449fe4b4c0347c4a34e43745d9b9b55144db3 verified exact.

## 2. Agent 06 frozen Champion evidence independently replayed

Python replay loaded exact archived sklearn and joblib models read-only; replayed **730/730 original and 472/472 locked** forecasts against stored feature vectors; no probability mismatch >1e-10 (maximum 2.22e-16). Five sport models, no new fitting. Source v1.6_raw TRACK_ONLY, source cutoff declared 2026-12-01 03:00Z, training lineage and production certification false, probability calibration false. Forecast snapshot generated 06:47:11Z: 215 raw rows, 168 active available research forecasts (NCAAB 117, NCAAF 8, NHL 23, NBA 19, NFL 1); 624 historical finals. No duplicate schedule keys. Original diagnostics exclude 24 absent/unverified finals, 1 score/tie, 170 not binary graded; locked diagnostics exclude 113 outside current capture window, 20 absent/unverified finals, 6 ungraded. 535 original / 333 observed-window lock records (not strict locks). All 156 overlapping metric and day-block interval endpoint fields matched independent role 06 output at tolerance 1e-12.

| Sport | Original n / accuracy / LL / Brier / ECE10 | Observed-window lock n / accuracy / LL / Brier / ECE10 |
|---|---|---|
| NBA | 94 / 61.70% / .665616 / .237320 / .093182 | 58 / 53.45% / .696155 / .251806 / .127262 |
| NHL | 71 / 50.70% / .712509 / .258968 / .151060 | 52 / 48.08% / .694679 / .250744 / .140038 |
| NFL | 30 / 70.00% / .589382 / .203221 / .136709 | 26 / 73.08% / .554110 / .189230 / .180943 |
| NCAAB | 327 / 75.54% / .510237 / .169898 / .062022 | 188 / 71.81% / .555603 / .189104 / .047671 |
| NCAAF | 13 / 61.54% / .610359 / .212474 / .130971 | 9 / 55.56% / .627405 / .221481 / .176328 |
| Aggregate descriptive only | 535 / 69.16% / .571252 / .196468 / .048638 | 333 / 64.56% / .603625 / .210536 / .070538 |

UTC-day block bootstrap 10,000 replicates seed 20261224: aggregate original accuracy 95% CI [64.96%,74.08%], observed-window locks [59.29%,71.43%]. NBA locked CI [38.33%,68.18%], NHL [34.78%,57.78%]; both locked LL/Brier marginally worse than no-skill 50/50 points (.693147/.25), uncertainty includes chance. These are reasons to investigate calibration, signal coverage and capture quality, not causal proof or modification authorization. On 333 same-event original/lock records, original accuracy 64.26%, observed locks 64.56%, paired delta +0.30 pp, CI [−1.64,+1.91] pp, no significant benefit. Chronological day analysis is an archived diagnostic, not certified leakage-free walk-forward validation. Neither historical labels nor source hashes establish feature visibility at decision time. 

Raw lock records: 173 LATE, 294 missing confirmation classification, 5 ON_TIME, all 5 timestamp-timely but publication_verified false; zero verified strict public locks. No contemporaneous historical odds fields in locked export. 20 **current snapshot** moneyline pairs ≠ historical settlement coverage. No ROI/drawdown claim. Source schedule/final identities remain exact; no retroactive schedule change inferred.

## 3. Agent 05 independently validated new cache evidence without substitution

Read-only public GitHub cache GETs (HTTP 200) identify one new model cache (ID 12849107581, key omniquant-v4-trained-2026-12-28, 635328 bytes) and one new audit archive cache (ID 12849075850, key omniquant-audit-archive-52229512579-1, 2799 bytes). This is **real new infrastructure**, not the original frozen artifact.

- Workflow run [52229515327](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52229515327), training job 161514448137: today's cache MISS, then `python adaptive_v4.py --torch`, fresh training at 05:13:03.955842Z (00:13 ET), cache saved 05:13:29Z. Log counts NBA 483, NCAAB 1774, NFL 228, NCAAF 92, NHL 623; four sports Torch-enabled, NCAAF not. These are observed training-game counts, not backtests. Existing workflow executed outside this agent's competition window; no trigger, training or modification by Agent05–07. Temporary verify training skipped; 22 workflow tests reported by role 05, not local QA tests.
- Audit run [52229512579](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52229512579), validate job 161514263060 creates new archive after cache miss.
- Backend run [52242086898](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52242086898) job 161553652117 successfully restored both new cache keys before publishing current snapshot. V4 log 89 graded incumbents: NBA 31, NHL 20, NCAAB 17, NFL 13, NCAAF 8; **0 genuine paired rows all sports, 0 selected V4 forecasts, TRACK_ONLY, production unchanged.**
- Original trained bytes/hash/training cutoff/immutable original source archive unavailable, cache metadata not digest and public inventory does not expose cache bytes. No original artifact found in accessible evidence, not proof inaccessible backup has been deleted. Newly trained cache must not be treated as original or mixed with Torch. Independent local prerequisite gate exit 2 on deliberately absent scratch recovery paths; no private ledger queried. All original strict metrics null.

## 4. Separate no-fit fixed-form research (not official competition)

Remote pins independently checked model Git blob 40ed3bec7cb76d4d01e20241f46005abb53563a7, SHA256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46; manifest confirms no-fit; wrapper Git blob fc4ddabed04eeceebe1901e97aaa0f9dbde89f06, SHA256 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb. Source hashes verified independently at exact user pins. **25+15 unit tests passed; re-executed full fresh archive diagnostic, byte-identical to Agent05.**

| Cohort | n | Fixed-form accuracy / LL / Brier | Champion accuracy / LL / Brier |
|---|---:|---|---|
| Archived original | 185 | 67.84% / .606805 / .210164 | 68.65% / .579805 / .200053 |
| Observed-window lock | 160 | 65.63% / .622101 / .217899 | 66.88% / .588126 / .204168 |

Observed-lock counts NBA 33, NHL 29, NFL 13, NCAAB 76, NCAAF 9. Both archival sets overlap and do not meet independent strict gates. Archive diagnostic fixed-form model inferior in aggregate predictive loss, no superiority by sport certified.

Distinct saved v1 capture Git blob ac93f244869f46a01927f1edc8ed58f23bd88747 SHA256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1; independently graded 2/2, 0 pending/excluded, NBA 1/NHL 1. Fixed accuracy 50%, LL .949523, Brier .370114; Champion same accuracy 50%, LL .734091, Brier .269944; no strict public Champion lock. Observation-based price pairs 2 but both >30-minute protocol maximum (NHL 1823.677 seconds, NBA 1831.838 seconds), bookmaker update timestamps absent. Wrapper permits 1-hour observation quotes for separate diagnostic only; **0 protocol-compliant contemporaneous quote pairs**, no verified fills, ROI/drawdown or strict score.

Legacy v2 capture exact Library file SHA256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015; 28/140 graded, 112 pending, 0 excluded; NBA 12/NFL 9/NHL 7/NCAAB 0/NCAAF 0. 58.93% accuracy half credit ties, LL .722080/Brier .262835. Champion comparator missing (0 pairs). Recomputed 140 probabilities independently, max error 2.22e-16 against fixed v1 formula, NOT proof of legacy v2 executable source hash. Both graded v1 events have identical full identity in legacy v2 capture; no pooling/double counting. Both separate grade outputs match Agent05 exactly after distinct execution timestamp omitted. Current immutable source/capture files not altered. 

## 5. Separate supervised feedback validated — no real fit

Exact authorized feedback source SHA256 dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1, immutable 40-entry seed SHA256 4f50f0a459a8a020549a4d9515d117126c98e45290ffabd5ca483759341de4a0. Updated manifest 60 distinct receipt paths, original 40 entries unchanged, 20 fresh; SHA256 661314015a0564f5d9aeabac621a1b8eace12a8e7bdba864d542a09e1ea774b8. Independently checked exact log lines for first seed job 159848911894, last seed job 161243879251, and latest successful job 161553652117, independently downloaded all three selected pinned remote receipt/gzip pairs, exact blob and receipt SHA match, capture no later than publication, same bytes as shared cache. Reverified every receipt/gzip hash from all 60 cached pinned pairs independently, no invalid proof entries. No re-fetch of 40 old logs. 9/9 self-tests passed. Actual inspect and as-of evaluation executed at 07:06:25Z; output byte-identical to Agent06, SHA256 1a0e038a8d6faa53f7e088379ab0716f8079d69f95da310efaa1a90c600fa5c1. Independently assembled gates using separate stdlib script; 58 unique matched official event/model keys, no repeated schedule identity, all published before exact T−1h. Repeated snapshot-row counts: 7281 rejected forecasts, 2183 invalid forecast occurrences, 25320 invalid label occurrences (not unique events; preserve exact identities rather than guess IDs).

| Sport | Unique matched | 24h embargo-ready | Classes home=0 / 1 | Max training at any historical evaluation | Walk-forward eligible / fit |
|---|---:|---:|---:|---:|---|
| NBA | 23 | 11 | 6 / 5 | 4 | 0 / no |
| NHL | 18 | 11 | 1 / 10 | 0 | 0 / no |
| NFL | 12 | 3 | 2 / 1 | 1 | 0 / no |
| NCAAF | 5 | 5 | 3 / 2 | 0 | 0 / no |
| NCAAB | 0 | 0 | 0 / 0 | 0 | 0 / no |

Minimum training 200 verified labeled per sport/model hash, 30 each class, 24h label-availability embargo; **all gates block fit**. Coefficients, paired raw/calibrated accuracy/Brier/log loss null for all sports; no OOS evidence, no model change or ROI. 58 receipts-derived eligible forecast observations are not frozen Champion locks, do not upgrade strict competition qualifications by assumption. Feedback captures publication and finals; original Champion feature/training lineage still uncertified.

## 6. Official scorecard protocol gates and acceptance

Weights fixed: log loss 25%, Brier 20%, OOS ROI 20%, accuracy 15%, ECE calibration 10%, drawdown 10%. Independent nine normalization unit assertions passed. 200 unique paired games ≥20 days/sport, ≥90% paired coverage, ≥100 settled eligible paper bets ≥20 days/model, contemporaneous quotes and settlement; two non-overlapping qualifying blocks, paired 95% intervals, durable promotion and owner approval required. Today zero original Challenger pairs, zero strict public Champion lock proof, no identical odds/settlement history, all metrics null; do not reweight or promote.

| Register ID | Verified status / next step |
|---|---|
| 07.01 | Verified existing preregistered protocol unchanged; 9 independent normalization checks. |
| 07.02 | PASS scoped diagnostic; 1202/1202 independent probability replay, 156 metric/interval fields matched. Strict not certified. |
| 07.03 | BLOCKED original authenticity/access/hash/cutoff/paired evidence; new Torch cache not substitute. |
| 07.04 | BLOCKED identical strict cohort: zero eligible paired games. |
| 07.05 | PARTIAL exact public original/final/observed-window identity; 5 timely timestamp locks, 0 verified publication, missing odds/settlement. |
| 07.06 | PARTIAL 10,000 independent day-block diagnostic intervals; no two-model paired statistical significance test possible. |
| 07.07 | Local immutable append ready; all 3 prior serialized run objects preserved byte-identical and historical Dec25 gap retained. Coordinator remote append/readback required. |
| 07.08 | BLOCKED no original paired eligible sports, no superior model certified. |
| 07.09 | PARTIAL promotion/rollback policy registered; no superiority or owner approval or promotion evidence; no changes. |
| 07.10 | No promotion, retain incumbent; independent review issued for Agent08 acceptance. |

Actionable ETA: original genuine backup/access/hash/cutoff/source lineage required; after provision 30–60 min independent provenance verification, 1–2 hours exact matched replay/QA on common data if eligible. If backup unavailable no recovery ETA. For Champion, continue verified timestamp capture/publication and immutable point-in-time source archive quality through existing authorized schedule, no modification now. Strict timestamped quote coverage and verified settlement are independent prerequisites. Fixed-form v1 capture complete; regrade only newly matched pending legacy finals in next authorized window, preserve versions. Separately approved future quote-guard revision should enforce <=30m instead of diagnostic hour and book/time proof before strict use. Feedback next qualifying fit waits until all per-sport count/class/time gates; no lower thresholds. Do not mark historical register source labels as certified completion. 

## 7. Actual commands and output handoff

Executed from dated workspace root; exact 3 SHA256 source inputs above, immutable code/manifest pins above. 25 fixed-form tests + 15 prospective tests + 9 feedback tests + 9 normalization assertions = 58 locally executed checks with expected pass, original gate deliberately exit 2. Additional cross-role comparison assertions and time-gate validation passed. No duplicate network historical sweep. 
```sh
python dec28/agent07/independent_replay_qa.py dec28/inputs > dec28/agent07/qa_replay.json
python dec28/agent07/check_frozen_challenger.py --bundle dec28/agent07/original_recovery_inputs/bundle.joblib --manifest dec28/agent07/original_recovery_inputs/manifest.json --ledger dec28/agent07/original_recovery_inputs/no_private_ledger_provided.json --evidence dec27/agent05/challenger_report_v1.0.json
# expected exit 2
python -m unittest discover -s dec28/agent05 -p 'test_agent05_form_challenger.py' -v
python dec28/agent05/agent05_prospective_capture.py test
python dec28/agent05/agent05_form_challenger.py dec28/inputs/outcome_predictions.json dec28/inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362 --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 > dec28/agent07/qa_fixed_form.json
# grade separately: v1 and v2 capture files and SHA above, same final SHA and source commit.
python dec28/agent05/agent05_prospective_capture.py grade --capture dec28/agent05/capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals dec28/inputs/historical_results.json --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 --source-commit 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 --output dec28/agent07/qa_capture_v1_grade.json
python dec28/agent05/agent05_prospective_capture.py grade --capture dec28/agent05/inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals dec28/inputs/historical_results.json --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 --source-commit 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 --output dec28/agent07/qa_legacy_v2_grade.json
python dec28/agent06/supervised_feedback.py --self-test
python dec28/agent06/supervised_feedback.py --manifest dec28/agent06/feedback_manifest_2026-12-28.json --cache dec28/agent06/archive_cache --inspect --output dec28/agent07/feedback_inspect_independent.json
python dec28/agent06/supervised_feedback.py --manifest dec28/agent06/feedback_manifest_2026-12-28.json --cache dec28/agent06/archive_cache --as-of 2026-12-28T07:06:25Z --output dec28/agent07/feedback_independent.json
python dec28/agent07/qa_feedback_time_gates.py dec28/agent06/feedback_manifest_2026-12-28.json dec28/agent06/feedback_manifest_seed.json dec28/agent06/archive_cache dec28/agent07/feedback_independent.json --as-of 2026-12-28T07:06:25Z > dec28/agent07/qa_feedback_time_gate_validation.json
python dec28/agent07/qa_crosscheck.py dec28 > dec28/agent07/qa_crosscheck.json
python dec28/agent07/append_scorecard.py dec27/agent07/cumulative_scorecard_v1.0.json dec28/agent07/qa_replay.json dec28/agent07/qa_challenger_gate.json > dec28/agent07/cumulative_scorecard_v1.0.json
```

**Agent08:** verified local canonical scorecard `cumulative_scorecard_v1.0.json`, SHA256 868358cb663f6348b7bdd54206cd0afd68175ac56cf1253cd724cd8c1f958fef, Git blob 69dc31442bfc06e6b1724ee0f4835bd6ed6585bc. Preserve prior dated history, append new run reports only; coordinator must verify remote exact readback on model-competition-reports. Independent replay/QA, blocker, separate diagnostic and feedback evidence files available for scoped handoff; no raw private ledger, cache binary data, or production writes. Local findings only until coordinator attests remote readback.
