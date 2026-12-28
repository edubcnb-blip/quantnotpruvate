# Agent 05 — 2026-12-28 competition evidence v1.0

**Assignment:** independently recover the original frozen adaptive_v4_shadow_1 and backtest only if legitimate original artifacts and time-aligned common data exist. Separately execute the owner-authorized, no-fit fixed-form research diagnostic and grade two distinct pre-existing captures. Scoped work completed during the 02:00–03:00 ET window; no workflow dispatch, model changes, private ledger access, paid services, production changes, deployment, or wager execution.

## Decision: original frozen Challenger still BLOCKED — meaningful new infrastructure evidence, not original recovery

- Exact current main pin: `27fcd014fed067188635e8a7f5f2aa0bf30d09c6`. Dec27 report head: `85d57883c579fc0f7a6e80cda0afbeb02807f004`. Scope since Dec27 17:28:34Z only, no 505-run repeat.
- **Direct public GitHub prefix inventory succeeded.** Found one `omniquant-v4-trained-2026-12-28` cache, ID 12849107581, 635,328 bytes, created 05:13:29.412626Z, last accessed 06:46:41.308808Z; one archive `omniquant-audit-archive-52229512579-1`, ID 12849075850, 2,799 bytes, created 05:12:27.994076Z, accessed 06:46:42.757554Z. Cache version strings are not bundle SHA-256. Public cache inventory enumerates real cache metadata; cache bytes are not exposed by the available read-only inventory/connector. Missing access to the bytes is separate from existence of these newly created caches.
- **Fresh training, not historical frozen artifact:** [V4 run 52229515327](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52229515327), head `e1d18ef6106f95a522f2bbd34c9400f0662e39c9`, actual job 161514448137 logged today's key MISS at 05:12:25Z, then restored history and the new audit archive. It ran `python adaptive_v4.py --torch`, recorded new training at 05:13:03.955842Z, and saved today's bundle cache at 05:13:29.4363273Z. Training counts: NBA 483, NCAAB 1,774, NFL 228, NCAAF 92, NHL 623; Torch true for NBA/NCAAB/NFL/NHL. These are observed workflow training counts, **not eligible original model evaluations**; this agent neither triggered nor participated in that training. The verify job 161513955002 ran 22 tests, OK; temporary validation skipped. No original historical bundle SHA, original cutoff, or source archive identity recovered.
- [Audit run 52229512579](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52229512579), validate job 161514263060, saved archive after a miss. The repo has one fresh artifact (`research-audit-scorecard`, ID 18023023077, 20,893 B, digest `cc612845ef83e57aec6250a800e8bbff3554e114951e95dabd9456b7e2637350`), not a V4 bundle. Release count 0; pinned tree 312 nontruncated entries, no tracked original bundle/ledger/manifest paths; V4 source Git blob `7dc4d343023e8e502c81b6ace5c5150f3ee2d8a4` and workflow blob `de6987a2660a714b1a23ec6d456800571b074535` present and do not establish original trained bytes.
- [Latest backend 52242086898](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52242086898), job 161553652117, successfully restored **both** new cache keys 06:46:41–43Z, logged V4_SHADOW at 06:47:29Z with 89 rows, zero paired grades, zero production-selected, TRACK_ONLY, production UNCHANGED. No score and no original frozen model execution. Research diagnostics below must never enter official scorecard.

| Sport | Shadow log graded incumbent | Genuine V4 paired | Freshly trained count (excluded) |
|---|---:|---:|---:|
| NBA | 31 | 0 | 483 |
| NCAAB | 17 | 0 | 1,774 |
| NFL | 13 | 0 | 228 |
| NCAAF | 8 | 0 | 92 |
| NHL | 20 | 0 | 623 |
| Total | 89 | 0 | 3,200 |

Original gate executable on deliberately absent local recovery paths: exit 2 BLOCKED, SHA null, verified cutoff null, 0 compatible paired rows. The gate's “private ledger missing” error describes the deliberately absent scratch fixture; no private ledger was accessed. All six official metric fields null. **No promotion.** Source code and cache metadata are not a valid substitute for original artifact, exact original hash and cutoff/lineage.

## Exact common input receipt

Independently recomputed Git blob and SHA-256 from shared exact pinned current bytes. Receipt and source hashes agree; verification log proves this particular remote archive receipt, not all older forecast observation times.

| File | Git blob | SHA-256 |
|---|---|---|
| public/outcome_predictions.json | `075b4563ec1099a25cabceb91551388e7743df29` | `b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362` |
| public/historical_results.json | `51c3c41acde5ad942738b4ebe6f955f837eaa6d2` | `eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087` |
| research_state/backend_runs/2026-12-28/52242086898.1.json | `6062386c21f58f6990d5a7a1d55eefb333627e00` | `2e453a0d7ea2d31beba30bbdf427916daba9413e6433c12be47c1622b56e5ed2` |

Receipt captured 06:47:29.949332Z, 624 finals, 215 snapshot rows, 168 winner forecasts, 20 snapshot moneyline quote pairs. At capture `UNVERIFIED_AT_CAPTURE`; actual separate successful backend job line at 06:47:36.0019096Z:
```
VERIFIED_DURABLE_RESEARCH_RECEIPT 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 research_state/backend_runs/2026-12-28/52242086898.1.json
```

## Separate authorized research only — fixed-form diagnostic actually executed

Pinned model/test/manifest [7345521b86d3c041001f739142aac01fd830199e](https://github.com/edubcnb-blip/quantnotpruvate/tree/7345521b86d3c041001f739142aac01fd830199e/research); computed model file SHA `92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46` matches manifest, Git blob `40ed3bec7cb76d4d01e20241f46005abb53563a7`; test SHA `f7c54ffbb5339485294b08341ad01f3b4b8c5f7d100b289f5f04d126bff0441a`; manifest SHA `17afbd1d79cecdc71618cd822139300c0e53951bea638c06166152ddda8d9915`. New inputs changed; **25/25 tests passed, full replay twice produced byte-identical SHA `a01a63ca40b265554d01d4befa0bc6b45579637b0e65045e0f4fb89ed293fe9a`.** Model uses fixed Beta(2,2)-smoothed home/away historical win rates, no training. Original archive and observed-lock cohorts overlap; do not pool.

| Diagnostic cohort | Matched n | Fixed form accuracy / LL / Brier / ECE10 | Champion accuracy / LL / Brier / ECE10 |
|---|---:|---|---|
| Archived original | 185 | 67.84% / .606805 / .210164 / .106348 | 68.65% / .579805 / .200053 / .069056 |
| Observed-lock | 160 | 65.63% / .622101 / .217899 / .133797 | 66.88% / .588126 / .204168 / .108537 |

Dec27 observed-lock n=132 → Dec28 n=160, not a disjoint fold; both accuracy rates are lower; fallback remains inferior in overall log loss and Brier. 7 UTC day blocks each (chronological diagnostic, not certified walk-forward fitting). Ties get half credit. Snapshot original inference 168/215 (47 excluded for model identity); no additional predictions published by Agent05 during this run.

| Sport | Original n | Form / Champion accuracy | Observed-lock n | Form / Champion accuracy |
|---|---:|---|---:|---|
| NBA | 43 | 61.63% / 58.14% | 33 | 63.64% / 51.52% |
| NHL | 29 | 41.38% / 55.17% | 29 | 44.83% / 48.28% |
| NFL | 15 | 66.67% / 53.33% | 13 | 61.54% / 53.85% |
| NCAAB | 85 | 81.18% / 82.35% | 76 | 76.97% / 84.21% |
| NCAAF | 13 | 61.54% / 61.54% | 9 | 50.00% / 55.56% |

Exact per-sport and daily log loss/Brier/calibration in `fixed_form_diagnostic_v1.0.json`; 730 original source rows (351 team ID mismatches, 14 unverified finals, 12 names mismatches, 168 not historical), observed-lock source exclusions 5 duplicate/invalid identities, 121 outside window, 173 team ID mismatches, 6 name mismatches, 7 unverified finals. This explains data attrition. No missing IDs guessed, controls enforce timestamps and model identity, no strict feature availability/source lineage proof, no out-of-sample ROI or drawdown.

## Prospective research — separate versions, no pooling

Wrapper pinned [e3d0b99be7f15d4b96581a91278e6d9f3de6c00d](https://github.com/edubcnb-blip/quantnotpruvate/blob/e3d0b99be7f15d4b96581a91278e6d9f3de6c00d/research/agent05_prospective_capture.py), verified Git blob `fc4ddabed04eeceebe1901e97aaa0f9dbde89f06`, SHA `9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb`. **15/15 wrapper tests passed**. No strict paired competition metrics.

1. V1 capture `8c320316c837b5135c158111449e524ee6e9d751` exact SHA `efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1`, captured Dec27 17:27:56Z; 2 graded, 2 Champion/market paired under this research wrapper, 0 pending, 0 excluded. NBA event 401910195 actual away winner, both missed; NHL event 401893005 actual home winner, both correct. Fallback 50%, LL .949523, Brier .370114, ECE .599564; Champion 50%, LL .734091, Brier .269944, ECE .511995. Market 0/2, LL 1.537469 / Brier .561510, only scoreboard observation prices (no bookmaker-updated timestamp, no executable odds or fill proof). Champion comparators not strict public locks. Two games cannot establish superiority. Grade output SHA `d88832a01096416abc649a0d145e9b8654eb904feebe57cd8541c5ebdb84c02f`.
2. Legacy v2 research capture exact SHA `24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015`, captured Dec27 07:27:27Z, 140 forecasts. 28 graded, 112 pending, 0 excluded, **0 Champion/market pairs**, accuracy 58.93%, LL .722080, Brier .262835, ECE .238171. NBA 12, NFL 9, NHL 7 (NCAAB 0/NCAAF 0); sport accuracies 70.83%, 66.67%, 28.57%; no comparable paired metrics. All 140 probabilities match v1 formula within 2.22e-16 but this does NOT prove legacy v2 source hash. Both v1 events overlap the legacy forecast list (full event/start/team identity); never merge or duplicate settlements. Grade output SHA `8ec75a1b4e6da8d32192d303e7fd472c8483f75a90bebf3cbcd0cac6242b5cf2`. Pending may include not-yet-played or absent/unverifiable finals; do not assume they are all future games.

## Exact commands run and local tests

Working directory `dec28/agent05`, pinned research sources next to each other, exact shared inputs at `../inputs/`:
```sh
python -m unittest discover -s . -p 'test_agent05_form_challenger.py' -v
python agent05_prospective_capture.py test
python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362 --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 > fixed_form_diagnostic_v1.0.json
# rerun with same arguments to inputs/fixed_form_repeat.json, then cmp (exit 0)
python agent05_prospective_capture.py grade --capture capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals ../inputs/historical_results.json --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 --source-commit 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 --output prospective_v1_grade_v1.0.json
python agent05_prospective_capture.py grade --capture inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals ../inputs/historical_results.json --finals-sha256 eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 --source-commit 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 --output legacy_v2_grade_v1.0.json
```
Original gate from working root:
```sh
python dec28/agent05/check_frozen_challenger.py --bundle dec28/agent05/recovered/v4_models/bundle.joblib --manifest dec28/agent05/recovered/v4_models/manifest.json --ledger dec28/agent05/recovered/backend_state/v4_ledger.json --evidence dec28/agent05/challenger_report_v1.0.json
# exit 2 expected; no original input bytes
```
New public human-auditable evidence GETs: `/actions/caches?key=omniquant-v4-trained-`, `/actions/caches?key=omniquant-audit-archive-`, `/actions/workflows/464709181/runs?created=>=2026-12-27T17:28:34Z`, `/actions/artifacts`, `/releases`, `/git/trees/27fcd014fed067188635e8a7f5f2aa0bf30d09c6?recursive=1`; connector jobs and logs for 52229515327, 52229512579, 52242086898. Extracted exact relevant non-sensitive log lines in `fresh_v4_log_evidence.json`. No external executable was dispatched. 40 independent local tests, zero failures; 22 previously completed workflow tests observed, not counted as local tests.

## Original register task status / actionable ETA

Historical source task labels not re-certified; status here based solely on today's evidence:
| ID | Status, immediate prerequisite |
|---|---|
| 05.01 | Blocked: locate original pre-existing backup, not newly trained cache |
| 05.02 | Blocked: original fitted bytes and immutable SHA-256 |
| 05.03 | Blocked: recover original cutoff, exact frozen source archive hash |
| 05.04 | Partial: real new cache exists/restores; original immutable storage absent/not accessible |
| 05.05 | Blocked original executable; separate fixed-form executable passed 40 tests |
| 05.06 | Blocked original replay; separate original/observed-lock diagnostics executed |
| 05.07 | Blocked certified walk-forward original; no-fit chronological blocks only |
| 05.08 | Blocked original leakage audit; independent diagnostic controls not full lineage |
| 05.09 | Blocked strict per-sport V4 metrics, zero pairs; separate results emitted |
| 05.10 | Partial: local evidence available for Agent07 and Agent08; remote readback to coordinator |

Once owner/authorized archive access identifies original genuine immutable bundle and cutoff manifest, read-only hash/lineage verification ~30–60 min; common eligible time/event/odds frozen replay ~1–2 h after prerequisites, then independently verify minimum sample and protocol. If no historical backup exists or access remains unavailable, no estimate for original recovery. No retraining workaround. Separate legacy pending grade on next authorized window after verified finals arrive; v1 capture fully graded. Score and promotion remain null/blocked. No duplicate scoring, rollback, owner approval, deployment, or model changes implied.

**Coordinator/Agent07 handoff:** use `challenger_report_v1.0.json`, `gate_output.json`, `fresh_v4_log_evidence.json`, `fixed_form_diagnostic_v1.0.json`, `prospective_v1_grade_v1.0.json`, `legacy_v2_grade_v1.0.json`, and the test logs. Agent07 to re-run independently; keep original official head-to-head score null and report fixed-form separately.
