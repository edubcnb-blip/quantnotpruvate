# Agent 07 independent competition QA — 2026-12-26 ET (v1.0)

**Decision: PASS frozen Champion diagnostic reproduction; BLOCKED strict competition; KEEP CHAMPION / NO PROMOTION.** This is a read-only model competition, not a production certification or betting ledger. No paid provider access, model fitting, release, deployment, production writes, wagers or private betting data.

## 1. Assignment and independent evidence

Agent 07 verifies both role reports against preregistered v1.0 scoring, identical cohort/odds/timestamps, unique identities, leakage constraints and minimum/statistical gates. Pinned source [4201a09ce25c32c02836da9009df74cc0c6949b2](https://github.com/edubcnb-blip/quantnotpruvate/commit/4201a09ce25c32c02836da9009df74cc0c6949b2), snapshot generated 2026-12-26 03:53:26Z (December 25 22:53 ET, not a contemporaneous live check). The separate report branch remained exactly commit 3fe0b3878bde163e6b9b8e7545ca3e185aa7c76c before this run; no persisted Dec25 immutable scorecard/run reports were present. Dec25 prior user-supplied observations are contextual only, not recreated results. The registered protocol commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316 and current branch both provided identical protocol blob **064417a531ca8278b98e297b197063fc099723d6**. Original Dec24 scorecard blob c77f8cabedc72321048197f886f6c71adb0054ca was verified. New dated scorecard deep-preserves its historical run; no overwrite or reconstructed missing day.

Actual commands:

```bash
sha256sum dec26/agent06/inputs/{models.zip,outcome_predictions.json,historical_results.json}
python dec26/agent07/independent_replay_qa.py dec26/agent06/inputs > dec26/agent07/qa_replay.json
python dec26/agent05/check_frozen_challenger.py \
  --bundle dec26/agent05/recovered/v4_models/bundle.joblib \
  --manifest dec26/agent05/recovered/v4_models/manifest.json \
  --ledger dec26/agent05/recovered/backend_state/v4_ledger.json \
  --evidence dec26/agent05/challenger_report_v1.0.json > dec26/agent07/qa_challenger_gate.json
cmp -s dec26/agent05/gate_output.json dec26/agent07/qa_challenger_gate.json
```

Independent replay exit 0, 591/591 original and 418/418 locked frozen model predictions matched probability at 1e-10 tolerance (max absolute error 2.22e-16), 0 mismatches, 0 duplicate rows across each original/locked/final set. Role06's aggregate and all five sport metrics independently matched within 1e-12. The Challenger gate is expected to fail closed with exit 2; outputs were byte-identical to Role05. Nine normalization tests passed. Source digests locally verified against the archived run's exact checksums and independently fetched pinned Git blob headers:

| Artifact | SHA-256 | Git blob SHA-1 |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| outcome_predictions.json | b8d3173fd4397a818dea132b860500d6be2b5ce220e9778e61b7727719266dfb | c64203f0e66807cf16cd721eae1c5d0648061475 |
| historical_results.json | e1a9f6d622efec9b1f54f4c131b014d404d29155ac68ff9491a0d462a52ec4b1 | ed511db2e4ccc18f4f2b1600cc78bb5e377b5fbe |

Archive cutoff declared 2026-12-01T03:00:00Z; diagnostic checks require prediction strictly after source cutoff plus 24h embargo, before start. Completion timestamps and original training reproducibility explicitly uncertified; no feature/time provenance reconstruction. Chronological unique sport/event/start/side/final outcome keys; final score/grade/identity and current T−4h to T−60m observed capture window checked. Finals are stored ESPN final scoreboard rows, not independently re-fetched from provider; no production proof inferred.

## 2. Champion independent results

| Cohort | Correct / eligible | UTC days | Accuracy | Log loss | Brier | ECE (10 bins) | 95% day-block accuracy CI |
|---|---:|---:|---:|---:|---:|---:|---|
| Original archived | 338/479 | 11 | 70.56% | 0.557074 | 0.190167 | 0.052448 | 66.49–76.39% |
| Observed lock window | 184/277 | 9 | 66.43% | 0.588031 | 0.203615 | 0.042979 | 61.51–76.02% |

10,000 whole-UTC-day blocks sampled at fixed seed 20261224; raw additive metric percentile intervals also recorded in qa_replay.json. Distinct archive snapshots overlap; never count as incremental independent test days. Original exclusions of 591 replayed = 99 not binary graded, 12 unverified or absent exact final, 1 score mismatch/tie; locked exclusions of 418 = 16 not binary graded, 12 unverified or absent exact final, 113 outside capture/current policy. Diagnostic eligibility is less strict than competition eligibility. Zero no-calls in either scored cohort.

| Sport | Original n / days / accuracy | Observed lock n / days / accuracy | Lock LL | Lock Brier | Strict paired |
|---|---|---|---:|---:|---:|
| NBA | 73 / 10 / 61.64% | 37 / 7 / 48.65% (18 correct) | 0.711391 | 0.258966 | 0 |
| NHL | 53 / 7 / 49.06% | 34 / 4 / 47.06% (16 correct) | 0.694032 | 0.250389 | 0 |
| NFL | 18 / 6 / 83.33% | 14 / 4 / 92.86% (13 correct) | 0.440911 | 0.138204 | 0 |
| NCAAB | 327 / 9 / 75.54% | 188 / 7 / 71.81% (135 correct) | 0.555603 | 0.189104 | 0 |
| NCAAF | 8 / 4 / 62.50% | 4 / 3 / 50.00% (2 correct) | 0.584989 | 0.204990 | 0 |

NBA and NHL combine 37 misses in 71 diagnostic observed-lock games; NBA raw LL/Brier worse than 0.5-probability reference (ln2, 0.25), NHL slightly worse, but their small archived samples are not proof of a future market edge or causal failure. For the **identical 277 locked events**, original was 182/277 correct (65.70%) vs locked 184/277 (66.43%), +0.72 percentage points (paired day-block 95% −0.83 to +1.99pp). Role06 uses Python random.Random with the same seed while this independent NumPy RNG creates minor Monte Carlo interval differences; both 10k day-block intervals include zero. LL original 0.594133 vs locked 0.588031, Brier 0.206348 vs 0.203615. Unpaired original 70.56% vs locked 66.43% is not an improvement comparison. Research-only investigate NBA/NHL point-in-time rest/lineup/goalie/pace/lag and availability, without feature edits or refitting.

**Zero timely actual confirmations:** among 418 historical lock rows, 124 explicit LATE, 294 confirmation status absent; 9 publication flags false, 409 absent. None of the 277 diagnostic observations satisfy actual timely-confirmation proof. No historical quote/price/moneyline fields in any locked row. Current publication evidence has 47 moneyline quote pairs at snapshot, not authenticated paired predecision quotes and settlements for the historical cohort. Do not assume prices or fill ROI. The source export has 108 prediction entries (83 research forecasts: NBA24/NHL25/NFL12/NCAAF7/NCAAB15; 25 unavailable NCAAB) and 564 archived finals. Uncertified/raw/un-calibrated remains explicit.

Coordinator independently audited prior snapshot: 57 additional original records all initially pending, 11 additional lock records, no removals and no probability shifts among overlapping keys. 12 previously decided original rows and 8 previously decided locked rows now pending due to changed final scheduled-start timestamps (original 10–120m; locked 10–60m). 11/12 and 7/8 names match exactly; one name changed. Keep strict exclusions; add authoritative append-only reschedule/identity corrections only when verified, not a loose event-ID join. This observation is a coordinator cross-snapshot check, not independently attributed to Agent07.

## 3. Challenger evidence independently confirmed

Read-only [backend 51892983492](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51892983492), job 160438512043: at 03:52:58Z V4 frozen package and archive cache misses. 03:53:42Z V4_SHADOW: version adaptive_v4_shadow_1, TRACK_ONLY, production UNCHANGED, production_selected=0, ledger_rows=35. Graded Champion ledger by sport NBA10/NCAAB17/NFL1/NCAAF3/NHL2; paired 0 in every sport. These are small ledger counts, not the separate frozen archive diagnostic above. [V4 run 51782896554](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51782896554) independently confirmed success of window gate only, verify and train skipped; no frozen artifact established. Role05 searched current tree/candidate branches/artifact releases and cache access; no retrievable bundle, manifest, source cutoff, original paired ledger or digest. Cache inventory endpoint unsupported; do not claim universal physical absence. Temporary PR-training validation is not a persistent frozen artifact and not an eligible substitute. No model inference by Challenger possible. Role05 gate reproduced exactly. All Challenger comparison metrics null.

## 4. Scorecard and promotion gates

Registered fixed weights: LL 25%, Brier 20%, ROI 20%, accuracy 15%, calibration ECE 10%, drawdown 10%. Normalization tests verified clipping and fixed formulas (LL clip(100−50L/ln2), Brier clip(100−50B/.25), ROI clip(50+500R), accuracy 100A, ECE clip(100(1−C/.20)), DD clip(100(1−D/.20))); perfect/neutral test vectors scored 100/50; gates, null, NaN and missing metrics all refuse scoring. **Not actual metrics or totals**. No partial or reweighted score.

| Gate | Independently verified status |
|---|---|
| Authentic Challenger hash/version/training source cutoff | FAIL — no retrievable bundle |
| Paired common event/time/odds/risk/verified final set | FAIL — 0 paired, all sports |
| Complete point-in-time feature/training lineage, leakage controls, strict timely lock | FAIL — uncertified; 0 timely confirmations |
| Two-sided timestamped ≤30m quotes and documented settlements | FAIL — no historical paired price/settlement evidence |
| ≥200 unique matched games and ≥20 UTC days per eligible sport; ≥90% paired coverage; ≥100 settled eligible research bets per model over ≥20 days | FAIL — 0 strict paired games, diagnostics only |
| Two consecutive disjoint qualifying blocks; lower 95% paired composite CI >0 plus preregistered component checks | FAIL — none, all paired metrics and interval null |
| Explicit owner approval | Not requested; no eligible promotion |

New append-only dated scorecard copy has two persisted run entries (Dec24 + Dec26), cumulative strict matched games 0, qualification 0, **Champion score null / Challenger score null**, promotion INELIGIBLE. Prior date/report remains unchanged; Dec25 missing immutable record explicitly tracked. All observed archived performance metrics reported separately from competition fields.

## 5. Actionable handoff to Agent 08

1. Recover only genuine existing Challenger bytes, immutable original version/hash/source cutoff/creation manifest and matching archived ledger (30–60 minutes if actually located; no ETA if absent). Do not rerun training or dispatch workaround.
2. Resolve timestamp and reproducible training lineage; record actual predecision forecast capture, timely lock, source feature as-of and final identity/verified reschedule corrections (engineering 1–3 h, live validation then fresh nonoverlapping holdout).
3. Preserve same-event two-sided moneyline quote timestamp/book/side/price and research settlement, no paid calls; retrospective market coverage cannot be repaired by guessing. Collect eligible prospective evidence when available, never invent a sample completion ETA.
4. Diagnose NBA/NHL weaknesses on frozen read-only evidence, separating confounders and capture lag. Confirm minimum per-sport and date counts and the two qualifying blocks before an independent weighted score. Owner approval only after credible sustained superiority.

No model or production changes, new training, deployment, paid provider requests or wager execution. No backtests fabricated.
