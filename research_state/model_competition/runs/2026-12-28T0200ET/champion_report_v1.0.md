# Agent 06 | Frozen Champion v1.6_raw | 2026-12-28 02:00–03:00 ET | v1.0

**Independent assignment:** Reproduce the frozen production incumbent on today's changed public archive; analyze exact original vs eligible observed locks, sport diagnostics and evidence quality; execute the separately owner-authorized supervised research feedback. No modification of the production model, Challenger, lock, ledger, deployment, or main. **Result:** 1,202/1,202 archived probabilities match; 535 original and 333 observed-lock diagnostic grades; 0 strict competition observations; feedback actually ran but no fits or out-of-sample calibrated pairs passed its gates. No promotion recommendation.

## 1. Pinned inputs / execution evidence

Main pinned to [27fcd014fed067188635e8a7f5f2aa0bf30d09c6](https://github.com/edubcnb-blip/quantnotpruvate/commit/27fcd014fed067188635e8a7f5f2aa0bf30d09c6). I independently confirmed all local SHA-256 and Git object hashes against the expected immutable source identities (shared retrieval, independent replay). Model bytes unchanged from Dec27. Dec27 immutable report manifest retrieved read-only at [85d57883c579fc0f7a6e80cda0afbeb02807f004](https://github.com/edubcnb-blip/quantnotpruvate/blob/85d57883c579fc0f7a6e80cda0afbeb02807f004/research_state/model_competition/runs/2026-12-27T0200ET/manifest_v1.0.json), matching previous replay SHA and outcome input SHA. No prior history overwritten.

| Input | SHA-256 | Git blob SHA |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| public/outcome_predictions.json | b0b2f95bc632d36c4e38a26cfd1707e18b38034e2eb63d221af4c82c932c7362 | 075b4563ec1099a25cabceb91551388e7743df29 |
| public/historical_results.json | eeab3f92eb0d35020421c4bc3bc529bde5c9108c50f9ec2be89a33b4e1bf8087 | 51c3c41acde5ad942738b4ebe6f955f837eaa6d2 |

Archive generated 2026-12-28T06:47:11.112051Z (01:47:11 ET), declared source latest 2026-12-01T03:00:00Z. TRACK_ONLY and frozen model hash above. Declared source cutoff + 24h embargo checked against forecast timestamp, but complete original training and feature lineage not independently proven. Artifact deserialization from trusted exact pinned repository bytes only. Five model bundles loaded with archived feature ordering (NBA LR; NFL, NHL, NCAAB, NCAAF RF). Historical finals from pinned ESPN scoreboard archive; not independently fetched from ESPN. 624 historical finals, no duplicate exact identity.

Actual commands from workspace root (read-only; stdout written to new dated research files):

```bash
python dec28/agent06/champion_replay.py dec28/inputs/models.zip dec28/inputs/outcome_predictions.json dec28/inputs/historical_results.json > dec28/agent06/champion_replay_actual.json
python dec28/agent06/error_diagnostic.py dec28/agent06/champion_replay_actual.json dec28/inputs/outcome_predictions.json > dec28/agent06/error_diagnostic_result.json
python dec28/agent06/incremental_diagnostic.py dec27/agent06/champion_replay_actual.json dec28/agent06/champion_replay_actual.json dec27/agent06/inputs/outcome_predictions.json dec28/inputs/outcome_predictions.json > dec28/agent06/incremental_diagnostic_result.json
python dec28/agent06/snapshot_diagnostics.py dec27/agent06/inputs/outcome_predictions.json dec28/inputs/outcome_predictions.json dec28/inputs/historical_results.json > dec28/agent06/snapshot_diagnostic_result.json
python -m py_compile dec28/agent06/{champion_replay,error_diagnostic,incremental_diagnostic,snapshot_diagnostics,feedback_quality_diagnostic,verify_feedback_archive,test_champion_evidence}.py
python dec28/agent06/test_champion_evidence.py
```

**Actual test counts:** 730/730 original, 472/472 archived lock probability matches (1,202 records, not unique games), max absolute error 2.22e−16. 12/12 separate frozen-evidence regression tests passed, including actual source hashes/blob IDs, exact final side/score checks, independent metric calculation, per-sport totals, 333 distinct same-event pairs, negative digest guard and refusal to infer strict publication. One initial snapshot diagnostic failed on previous-day hard-coded hash as expected; updated only the local research executable's pins, reran successfully. All seven scripts compiled. Environment Python 3.12.16, numpy 2.3.5, pandas 2.2.3, joblib 1.5.3, sklearn 1.8.0. Reproduction output SHA-256 `3ac94dbef0328135a4d61d90ae640d1e16c38e1a2c2f32842550175aef818872`; previous replay SHA `f7abdad5f5df34a74780d057c8cdc70c0162504a74c2dc1380cbbaf63ef6d4a1`. Output hashes recorded in champion_metrics.json. Tests and execution logs included.

## 2. Current snapshot / lock eligibility

168 current research forecasts (NBA19, NFL1, NHL23, NCAAB117, NCAAF8) from 215 records; 47 NCAAB unavailable for insufficient team history. 730 archive originals, 472 archive locks. 56 new original archive records pending. 28 new locked raw rows (16 correct,12 incorrect); 40 original pending grades became decided, 8 prior lock pending grades became decided. No previously decided grade moved to pending. No raw archived probability revisions or removals across previous/current sources.

472 archived locks: 472 observed before recorded cutoff, 471 before actual T−60m; 467 current T−60m capture policy. **5** ordered (prediction ≤ observation ≤ confirmation ≤ cutoff ≤ T−60) confirmation timestamps, versus 3 yesterday; 173 late confirmations, 294 missing, 58 confirmation after start. All 5 time-valid records have publication_verified=false; 2/5 correct. The two incremental time-valid records: NBA 401910195 incorrect, NHL 401893007 correct. Zero publication_verified=true across entire locked archive. Thus **zero strict verified competition locks**. No odds/quote/price/bookmaker/stake fields in archived results. No market price assumption, no ROI/drawdown estimate.

Grade exclusions after exact frozen probability replay: original 170 pending/nonbinary, 24 unverified matched final identity/absent, 1 score mismatch/tie; observed lock 113 outside current capture policy, 20 unverified matched final identity/absent, 6 nonbinary. Exact event/start/sides/scores and verified original grade identity applied. Archived eligible lock is captured T−4h to T−60m, not automatically proven durable locked publication or fully verified point-in-time.

## 3. Observed diagnostic results, not strict walk-forward competition

| Sport | Original n | Correct | Acc. | Brier | Log loss | ECE10 | Observed lock n | Correct | Acc. | Brier | Log loss | ECE10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 535 | 370 | 69.16% | .19647 | .57125 | .04864 | 333 | 215 | 64.56% | .21054 | .60362 | .07054 |
| NBA | 94 | 58 | 61.70% | .23732 | .66562 | .09318 | 58 | 31 | 53.45% | .25181 | .69615 | .12726 |
| NFL | 30 | 21 | 70.00% | .20322 | .58938 | .13671 | 26 | 19 | 73.08% | .18923 | .55411 | .18094 |
| NHL | 71 | 36 | 50.70% | .25897 | .71251 | .15106 | 52 | 25 | 48.08% | .25074 | .69468 | .14004 |
| NCAAB | 327 | 247 | 75.54% | .16990 | .51024 | .06202 | 188 | 135 | 71.81% | .18910 | .55560 | .04767 |
| NCAAF | 13 | 8 | 61.54% | .21247 | .61036 | .13097 | 9 | 5 | 55.56% | .22148 | .62740 | .17633 |

10-bin ECE is home probability expected calibration error (descriptive, no calibration fit). Day-block bootstrap (10,000 resamples, predetermined seed) descriptive 95% original accuracy [64.96%,74.08%], Brier [.17811,.21249], log loss [.52880,.60790]; observed lock accuracy [59.29%,71.43%], Brier [.18749,.22812], log loss [.55182,.64345]. 13 original + 11 observed-lock UTC game days (overlap), not independent training/test splits. No OOS claim: complete source availability and immutable per-feature provenance remain missing; actual archived model probabilities reproducible, but historic strict walk-forward validation not established. No same-odds paired Challenger cohort.

### Increment only (not double counted)

Previous original n507 354/507 (69.82%), observed lock n305 199/305 (65.25%). Today both cohorts +28 graded diagnostic games, no prior p/y changes, no removals. Added rows (same 28 events): 16/28 (57.14%) both original and lock; Brier original .23994, lock .23644; loss .66934 vs .66188. Added NBA12 8/12, NFL9 5/9, NHL7 3/7; zero added NCAAB/NCAAF. Accuracy fell vs prior cumulative, not improved. Degradation is empirical, not evidence of changed model (same hash).

### Distinguish selection effects from lock timing

On the 333 exact same events (NOT different models), original 214/333 64.26% vs lock 215/333 64.56% (+0.30 pp, 8 improved/7 worsened, day-block accuracy delta 95% [-1.60,+1.90] pp, McNemar illustrative p=1). Lock minus original log loss −.007054, Brier −.003213, day-block intervals [−.01001,−.00238] and [−.004764,−.000846]. So the difference between the full cohort 69.16% and lock 64.56% is predominantly event selection, not demonstrated lock deterioration. NBA same event 33→31/58; NHL 27→25/52; NCAAB 130→135/188; NFL 19→19/26; NCAAF 5→5/9. This is not an incumbent-vs-Challenger competition.

### NBA diagnostic

NBA lock 31/58 vs original 58/94; same-event 33→31/58 (−3.45 pp), two improved and four worsened, accuracy interval crosses zero. Lock mean confidence 61.57% but hit 53.45% = 8.12 pp overconfidence. Near-coin <60% confidence: 15/28 (53.57%); 70%+ 8/10 (80%, too few). Locked model .69615 loss/.25181 Brier slightly worse than fixed 0.5 forecast (.69315/.25), both block intervals vs coin include zero; do not infer causal deterioration. Action: retain raw Champion, accumulate immutable time-valid NBA labels, investigate what changed in final-vs-observed features including lineup availability and schedule IDs; do not add new features or trust calibration until validated. The new supervised feedback check provides NBA11 embargoed labels, not 200.

### NHL diagnostic

NHL observed lock 25/52 (48.08%), same-event 27→25 (−3.85 pp), two worsened and zero improved (small sample). Home win 33/52 (63.46%) vs home picks 22/52 (42.31%); mean confidence 56.79%, actual hit 48.08% (+8.71 pp overconfidence). 38/52 near-coin: 17/38 correct (44.74%); no observed-lock 70%+ forecasts. NHL point loss .69468 and Brier .25074 slightly worse than fixed 0.5; block CI crosses zero. This identifies low discrimination and possible home-context misalignment as hypotheses, not root cause. Action: verify stable team IDs, same timestamp home/away orientation, prospective goalie/lineup/time evidence only in separately authorized research, collect full immutable cohort before calibration. Tiny NHL training class 1 away win vs 10 home wins, cannot fit safely.

### Confidence bins, no training

| Confidence | Original n, accuracy | Observed lock n, accuracy | Observed lock mean confidence |
|---|---:|---:|---:|
| .50–.60 | 178,59.55% | 126,54.76% | 54.87% |
| .60–.70 | 156,63.46% | 96,57.29% | 64.71% |
| .70–.80 | 90,70.00% | 56,71.43% | 74.20% |
| .80–.90 | 76,88.16% | 38,89.47% | 84.86% |
| .90–1.00 | 35,100% | 17,100% | 92.79% |

Small sample at high confidence does not justify thresholds or staking. Diagnostic code computes exact counts and bins; no prices or validated OOS returns.

## 4. Separate owner-authorized supervised research feedback — ACTUALLY EXECUTED

Pinned source [94487d111ffb29bc92a7fb823f96496359ded866](https://github.com/edubcnb-blip/quantnotpruvate/blob/94487d111ffb29bc92a7fb823f96496359ded866/research/supervised_feedback.py) SHA-256 `dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1`, Git blob `559d1ac9aa63de49d005c804f8247ae9b78f1a33`. Immutable 40-entry seed [96e9483860b6491df5eabf2edb81c55d88b8f4ee](https://github.com/edubcnb-blip/quantnotpruvate/blob/96e9483860b6491df5eabf2edb81c55d88b8f4ee/research/supervised_feedback_manifest_2026-12-27.json) SHA-256 `4f50f0a459a8a020549a4d9515d117126c98e45290ffabd5ca483759341de4a0`, Git blob `b1fe39da11be52c15b58c9bf5e9ee240cfd020ff`. Source and seed independently confirmed exact bytes. 9/9 pinned source self-tests passed.

Enumerated 20 successful **new** backend runs since seed final publication 2026-12-27T17:32:32.4165206Z. Public GitHub REST job listing 20/20 verified success, raw unauthenticated log endpoint returned HTTP403 (requires admin), authenticated connected GitHub decoded-log tool returned all **20 actual** timestamped successful verification lines. Not inferred from commit times, no log echo mistaken for readback proof. All 20 new receipt paths unique, appended after immutable 40 seed; no old log sweep. GitHub pinned-main tree metadata for 40 new receipt/snapshot path blobs, then exact raw files retrieved at each log's immutable commit (not main); computed Git blob IDs matched tree metadata, receipt compressed SHA-256 matched actual gzip, identity/scope/mode/time checks passed. **60/60 receipt+gzip pairs verified, 120 blobs**, no invalid entries. Latest independently verified marker:

```text
job 161553652117
2026-12-28T06:47:36.0019096Z VERIFIED_DURABLE_RESEARCH_RECEIPT 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 research_state/backend_runs/2026-12-28/52242086898.1.json
receipt blob 6062386c21f58f6990d5a7a1d55eefb333627e00
snapshot blob ad35a3249be227c9c51309389e69a99dbe52dcca
```

Saved narrow actual proofs, successful job IDs, blob metadata, manifest, and archive validation separately. No raw private logs or snapshot data published. Actual commands, inside permitted window:

```bash
python dec28/agent06/supervised_feedback.py --self-test
python dec28/agent06/verify_feedback_archive.py dec28/agent06/feedback_manifest_seed.json dec28/agent06/archive_cache dec28/agent06/raw/seed_archive_validation.json
python dec28/agent06/verify_feedback_archive.py dec28/agent06/feedback_manifest_2026-12-28.json dec28/agent06/archive_cache dec28/agent06/feedback_archive_validation.json
python dec28/agent06/supervised_feedback.py --manifest dec28/agent06/feedback_manifest_2026-12-28.json --cache dec28/agent06/archive_cache --inspect --output dec28/agent06/feedback_inspect.json
python dec28/agent06/supervised_feedback.py --manifest dec28/agent06/feedback_manifest_2026-12-28.json --cache dec28/agent06/archive_cache --as-of 2026-12-28T07:06:25Z --output dec28/agent06/feedback_result.json
python dec28/agent06/feedback_quality_diagnostic.py dec28/agent06/feedback_manifest_2026-12-28.json dec28/agent06/archive_cache dec28/agent06/feedback_quality_diagnostic_result.json
```

Actual run as-of 02:06:25 ET. Manifest SHA-256 `661314015a0564f5d9aeabac621a1b8eace12a8e7bdba864d542a09e1ea774b8`; inspect SHA `c07857129aafd4dfccf41f339f21416e038aed55c07753dacba5699427a2429b`; result SHA `1a0e038a8d6faa53f7e088379ab0716f8079d69f95da310efaa1a90c600fa5c1`. Agent07 separately reran exact as-of evaluation yielding byte-identical result and checked selected raw proof blobs (message verified, Agent07 to report independently). Receipt archive availability proof is not feature training lineage, proof of strict frozen-model comparability, or settlement price provenance.

| Sport | Matched, unique | 24h embargoed training labels | Home / away winners | Additional eligible train labels needed for 200 (also need min30 per class) | Fit / paired walk-forward |
|---|---:|---:|---:|---:|---|
| NBA | 23 | 11 | 5/6 | 189 | no / null |
| NHL | 18 | 11 | 10/1 | 189 | no / null |
| NFL | 12 | 3 | 1/2 | 197 | no / null |
| NCAAF | 5 | 5 | 2/3 | 195 | no / null |
| NCAAB | 0 | 0 | — | 200 | no group / null |
| Total | 58 | 30 | not pooled | sport-specific gates | NO FIT |

Hold gates min200 per sport/model SHA, min30 of each class, 24h embargo, and min100 paired OOS rows for research evaluation. Every group INSUFFICIENT_VERIFIED_LABELS and INSUFFICIENT_OUT_OF_SAMPLE. Zero coefficients, null paired raw/calibrated accuracy/Brier/log loss, production_eligible=false. The 58 are durable publication + label matches under the research script, not 58 strict competition locks and not a fitness claim. No new Challenger recovery. No deployed layer or modified incumbent. Training not performed because gates correctly blocked it.

**Concrete feedback data diagnosis**: seed 40 had 40 eligible forecasts, 30 matched labels, 10 pending; 20 fresh receipts advanced to 58 eligible and 58 matched (+28 matched), all 60 history/outcomes marked FRESH. Independent helper reproduced exact pinned invalid counters:
- 7,281 rejected forecast **occurrences**, 7,211 outside T−4h prediction/observation condition; 70 publication after cutoff.
- 2,183 invalid forecast occurrences (51 distinct sport/event IDs), first failure missing `cutoff_utc`.
- 25,320 invalid label occurrences (422 distinct sport/event IDs), first failure missing `home_id`, across 60 archived snapshots. NCAAB 18,120 repeated occurrences, NBA 3,120, NHL 2,580, NFL 960, NCAAF 540. Not independent samples; an invalid historical revision may later have a valid version. Never fabricate historical IDs/publication.
- This explains why 624 historical final records do not equal 624 point-in-time training labels. Next opportunity: prospective stable ID completeness, cutoff propagation and timely readback proof, capture in proper window; keep immutable source records and no lowered gates. NCAAB currently zero feedback matched labels. User approval required before production capture/identity changes; no ETA to reach fair capacity without sport schedule/actual valid publication rate. Recheck next authorized 02:00–03:00 ET run.

## 5. Task register evidence and accountable blockers

Original historical labels kept distinct from today's scoped evidence. No register write.

| Task | Today's status | Action / blocker |
|---|---|---|
| 06.01 | PASS_SCOPED | 1,202 reproduced, 12 tests; strict historical replay waits on provenance, no production mutation. |
| 06.02 | PASS_SCOPED | 535/333 graded diagnostic baseline, not strict competition. |
| 06.03 | PARTIAL | NBA near coin, confidence gap, same-event analysis; collect prospectively proven labels/features and verify identity. Recheck next session. |
| 06.04 | PARTIAL | NHL near coin, home pick mismatch, sparse confidence and training class. Collect prospectively proven labels, inspect home/away orientation. Recheck next session. |
| 06.05 | PASS_SCOPED | Diagnostic Brier actual computed; strict paired comparison blocked by common evidence. |
| 06.06 | PASS_SCOPED | Diagnostic log loss actual computed; strict paired comparison blocked. |
| 06.07 | PARTIAL | Calibration ECE and bins quantified; feedback actually executed, 0 fits/paired OOS. Min200 per sport+model and min30 class with embargo. |
| 06.08 | BLOCKED | Historical matched timestamped market odds absent. No ROI/drawdown; need public verified contemporaneous odds snapshots and common risk rules. No ETA absent evidence. |
| 06.09 | PASS_SCOPED | Confidence bins separately for original and observed lock, sport-level high and near-coin analyses. |
| 06.10 | READY_FOR_COORDINATOR_READBACK | Report and reproducible evidence handed to independent Agent07 and coordinator root/08. Must verify remote append-only commit/readback before marking publication complete. |

**Recommendation to Agent08:** Champion remains master; no score/promotion and no deployment. Accuracy diagnostics slipped, not improved. Recover common genuine frozen Challenger evidence using Agent05 only, preserve distinct research feedback and diagnostic cohorts. Missing contemporaneous prices, trusted features and strict common event/odds/lock proof means six weighted official score components remain unavailable; do not substitute descriptive metrics or research calibration for official competition. Next daily session: only fresh receipts/changed pinned input SHAs, no repeated historical sweep. Maintain min sample and embargo, and report acquisition/time identity blockers independently. No paid requests, no private betting data, no wagers, no main/production changes, no training workaround, no fabricated result; no promotion.
