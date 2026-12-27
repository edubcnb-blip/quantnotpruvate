# Agent 07 independent competition QA — 2026-12-27 ET (v1.0)

**Decision: PASS scoped frozen-Champion diagnosis; BLOCKED strict two-model comparison; KEEP CHAMPION / NO PROMOTION.** Independently reproduced role evidence. No code or model deployment, retraining, provider requests, wagers, production writes, or private betting data.

## 1. Assignment, inputs and executable checks
Agent 07 independently validates staged Agents 05 and 06 evidence under registered protocol v1.0, checks exact cohort, timestamps, sources, odds, statistical confidence and risk rules, and prepares a new append-only dated cumulative scorecard. Repository write and exact-head readback are coordinator responsibilities. Pinned source commit [f22e7108a1f217966050b552fe39add1dd03bddf](https://github.com/edubcnb-blip/quantnotpruvate/commit/f22e7108a1f217966050b552fe39add1dd03bddf), prior report branch [da70cc2c078c83ce8550cdfbae1c2a45486d32cc](https://github.com/edubcnb-blip/quantnotpruvate/commit/da70cc2c078c83ce8550cdfbae1c2a45486d32cc), same original protocol commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316. Registered protocol read from report branch has Git blob SHA 064417a531ca8278b98e297b197063fc099723d6, unchanged vs Dec26. Most recent dated scorecard Dec26 blob 384b001cd79bcf871391c074d6a2b80349e357dd exactly matches local previous history, including Dec24 and Dec26 run objects and explicit missing Dec25 archival report; not the older root scorecard. No duplicate historical Actions sweep or backfilled Dec25 record.

Champion outcome snapshot generated Dec27 **01:01:57 ET** (06:01:57.169100 UTC); 140 research forecasts over 183 prediction rows (43 unavailable/tied). This pinned snapshot is not a contemporaneous live-production claim. Declared source cutoff 2026-12-01 03:00 UTC, same frozen model, production certification/calibration false. Frozen model archive unchanged compared Dec26; historical finals and outcomes changed, receipt corroborates hashes.

| Material | SHA-256 | Git blob SHA-1 |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| public/outcome_predictions.json | 50398bca5f1b834b57c81382ceb4219c21fedec68e891a74e871c11b6bb2a9ef | 6025eb697fb6b337abf0bcd4480568d1e9d17ec9 |
| public/historical_results.json | cb1ff83ef58712c92ccff23e5b135387d913413be011b439701bc824501a7ef4 | eaa4b262f50f0adb574fd49c07e62cc328277d33 |

All three local hashes recomputed; changed sources matched receipt and independent pinned Git blob reads. Receipt [52066105412.1](https://github.com/edubcnb-blip/quantnotpruvate/blob/f22e7108a1f217966050b552fe39add1dd03bddf/research_state/backend_runs/2026-12-27/52066105412.1.json), blob adfdb157496998947af6cc4408488e1c058f6cdb, captured 01:02:21 ET. The capture is UNVERIFIED_AT_CAPTURE, 29 current moneyline quote pairs; not timestamp-matched historical quotes or verified paper settlement.

Actual commands from shared audit scratch (read-only inputs, local output only):

```bash
sha256sum dec27/agent06/inputs/{models.zip,outcome_predictions.json,historical_results.json}
git hash-object dec26/agent07/cumulative_scorecard_v1.0.json
python -m py_compile dec27/agent07/independent_replay_qa.py dec27/agent07/append_scorecard.py
python dec27/agent07/independent_replay_qa.py dec27/agent06/inputs > dec27/agent07/qa_replay.json
python dec27/agent05/check_frozen_challenger.py \
  --bundle dec27/agent05/recovered/v4_models/bundle.joblib \
  --manifest dec27/agent05/recovered/v4_models/manifest.json \
  --ledger dec27/agent05/recovered/backend_state/v4_ledger.json \
  --evidence dec27/agent05/challenger_report_v1.0.json > dec27/agent07/qa_challenger_gate.json
cmp -s dec27/agent05/gate_output.json dec27/agent07/qa_challenger_gate.json
python dec27/agent05/validate_fresh_observations.py dec27/agent05/challenger_report_v1.0.json > dec27/agent07/qa_challenger_fresh_validation.json
cmp -s dec27/agent05/fresh_observations_validation.json dec27/agent07/qa_challenger_fresh_validation.json
python dec27/agent07/append_scorecard.py dec26/agent07/cumulative_scorecard_v1.0.json \
  dec27/agent07/qa_replay.json dec27/agent07/qa_challenger_gate.json > dec27/agent07/cumulative_scorecard_v1.0.json
```

Independent replay exit 0 (674 original + 444 locked numeric probabilities; **1,118/1,118** within 1e-10, max absolute error 2.22e-16, zero mismatches). Exact source archive unchanged. Nine normalization unit tests passed. 72 independent cross-checks of Agent06 aggregate and per-sport n, UTC days, correct, accuracy, log loss, Brier passed within 1e-12, zero mismatches. Agent05 gate exit 2 as intended, output matched byte-for-byte; its fresh validation exit 0 (41 assertions) matched byte-for-byte. Scorecard script verifies exact prior blob, protocol/weights, previous run IDs and null mandatory gates; exit 0, previous two run objects deep-equal, six metrics plus weighted total null for both models. Local tests verify report integrity, not production certification or access to unavailable Challenger artifacts. The unavailable research ledger path checked by gate is not a private betting ledger; no private data accessed.

## 2. Champion independent results
The independent replay reconstructs probabilities from archived pregame features against frozen trusted model bytes; it does not refit. Unique sport/event/start identity, same home/away and final result/score, verified original final identity, as-of prediction after declared cutoff+24h and before start. No data is shuffled or future odds substituted. Original feature completion/training provenance not certified; stored ESPN final scoreboard rows are not independently re-fetched provider finals. Archive replay is therefore descriptive only.

| Diagnostic cohort | Correct / eligible | UTC days | Accuracy | Log loss | Brier | 10-bin ECE | 95% UTC day-block accuracy |
|---|---:|---:|---:|---:|---:|---:|---|
| Original | 354/507 | 12 | 69.82% | .565834 | .194067 | .051669 | 65.63–75.06% |
| Observed lock window | 199/305 | 10 | 65.25% | .598277 | .208158 | .048800 | 59.48–73.06% |

10,000 resamples of whole UTC event days with seed 20261224, 95% percentile intervals. Additive loss intervals in qa_replay.json. Zero duplicate identities within original, locked, finals. 0 no-calls in eligible diagnostic cohorts. Of 674 original records: 154 nonbinary grade, 12 unverified/absent exact final, 1 mismatching/tied score excluded. Of 444 observed-lock records: 113 outside current T−4h through T−60m capture/policy, 12 unverified/absent exact final, 14 nonbinary grade excluded. Exclusion categories applied sequentially; all denominators reconcile. Time span and identity differ between archive sections; only identical-game original vs lock comparison can describe refresh change.

| Sport | Original n / days / accuracy | Observed lock n / days / accuracy | Lock LL | Lock Brier | Lock ECE | Strict pairs |
|---|---|---|---:|---:|---:|---:|
| NBA | 82 / 11 / 60.98% | 46 / 8 / 50.00% (23 correct) | .710927 | .258938 | .123125 | 0 |
| NHL | 64 / 9 / 51.56% | 45 / 6 / 48.89% (22 correct) | .690732 | .248827 | .146674 | 0 |
| NFL | 21 / 8 / 76.19% | 17 / 6 / 82.35% (14 correct) | .505228 | .166749 | .215407 | 0 |
| NCAAB | 327 / 9 / 75.54% | 188 / 7 / 71.81% (135 correct) | .555603 | .189104 | .047671 | 0 |
| NCAAF | 13 / 6 / 61.54% | 9 / 5 / 55.56% (5 correct) | .627405 | .221481 | .176328 | 0 |

NBA/NHL 46 misses across 91 observed locks. NBA LL/Brier worse than fixed 0.5-probability diagnostic reference ln2/.25; NHL slightly better on probability losses but accuracy still below 50%. Sample does not establish causal failure or betting edge. Agent06 observed mean forecast-side confidence NBA 62.02% vs 50.00% accuracy; NHL 56.88% vs 48.89%; low-confidence-heavy and sparse high confidence NHL. Audit predecision rest/lineup/goalie/pace availability and refresh latency by sport on read-only archived inputs, not train or tune on holdout.

**Identical 305 diagnostic lock events:** original 198/305 vs locked 199/305, +0.328 percentage points. 95% paired UTC-day bootstrap interval −1.569 to +1.535pp includes zero. Original LL .605293 → locked .598277, Brier .211345 → .208158; a same-model timing diagnostic, not a two-model contest. Agent06 independently used Python RNG with same seed; small Monte Carlo variation in interval expected; both intervals include zero. Raw aggregate original vs locked accuracy measures different events and is not a refresh comparison.

### New lock timing progress, still not verified publication
Current archive lock statuses 3 ON_TIME, 147 LATE, 294 missing; 35 publication flags false, 409 absent. Independent replay revalidated 3 observed-window, graded, timestamp-consistent confirmations:

| Sport/event | Confirmed UTC | Cutoff UTC | Publication verified | Grade |
|---|---|---|---|---|
| NBA 401910188 | Dec26 19:29:54.231495 | Dec26 19:30 | false | INCORRECT |
| NCAAF 401874419 | Dec26 19:29:54.231495 | Dec26 19:30 | false | INCORRECT |
| NBA 401910194 | Dec27 02:26:26.601258 | Dec27 02:30 | false | CORRECT |

3 actual recorded timestamps satisfy prediction ≤ observation ≤ confirmed ≤ cutoff; one correct. **0 publication-verified strict eligible locks**, no proof immutable timely publication, no point-in-time training/feature lineage, no historical paired odds/settlement. Distinguish time label from proof. Data cutoffs cannot be retrospectively recreated. No quote/odds/moneyline fields in any locked row. Active forecasts by sport NBA25/NHL25/NFL10/NCAAB75/NCAAF5, no production verification inferred.

Coordinator cross-snapshot audit: archived originals +83 (all new pending), locks +26 (15 correct/11 incorrect); no removed rows, probability changes on overlapping keys, or previously-decided→pending reversion since Dec26. Previous 12 original and 8 lock quarantines remain pending. This is coordinator's distinct source-delta evidence, not attributed as Agent07 independent computation. Preserve previous report history and require new authoritative exact event/start/side verification; no loose ID join.

## 3. Fresh Challenger verification
Agent07 independently checked [scheduled V4 51942382922](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51942382922): window job 160595635482 success, verify 160595685691 skipped, train 160595685767 skipped; actual log at 11:39:35.2271291 UTC Dec26 "Outside approved overnight window; training deferred." Run artifact list empty. This is no training or saved artifact evidence. Latest [backend 52066105412](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52066105412) job 160989961039 independently fetched, actual model cache and historical archive restore misses at 06:01:31.8475057Z and 06:01:32.2127740Z. V4_SHADOW 06:02:21.1206165Z: adaptive_v4_shadow_1 TRACK_ONLY, production unchanged, selected 0, ledger 61, sports NBA19/NFL4/NHL13/NCAAB17/NCAAF8 graded Champion, 0 paired in all five sports. Backend run artifact list empty. These shadow ledger counts are not comparable cohort performance.

Agent05 fresh scope 41 new Actions runs, including 16 relevant backend jobs with both cache misses, and new V4 gated window; its evidence validator's 41 assertions reproduced, output identical. Agent05 examined current tree/artifacts/releases; no retrievable frozen bundle, chain, or ledger. Cache inventory access unsupported, not proof physical absence from every backup. Fresh direct observations and independent availability gate corroborate. No use temporary PR fit, Torch or another shadow model. Challenger digest/source cutoff unknown, zero actual Challenger executions or scored pairs. Agent05 gate output SHA-256 b573de2ed8bb3366f0102c9f1b4bb9428ef84e41da456034da7eb3c8dfee07c0, fresh validator result 1b50e9552750641ea7f74374bba068379140b4818f2dbae8faf6674241e2d250.

## 4. Protocol scoring and decision
Weights unchanged: log loss 25%, Brier 20%, verified research ROI 20%, accuracy 15%, calibration ECE 10%, max drawdown 10%. Registered clip scales verified; perfect hypothetical fixture 100, neutral 50, missing value, NaN, absent/gate-fail returns null, caps validated; **not actual model scores**. Only eligible paired metrics accepted. No reweight/missing fills.

| Required criterion | Current independent evidence |
|---|---|
| Frozen authentic Challenger digest, source cutoff, training/research archive | BLOCKED — absent from examined sources, cache listing access unsupported |
| Identical predecision timestamps, event/side/source identity, odds and verified final/settlement | BLOCKED — zero pairs, all sports |
| Proven training, point-in-time feature lineage and immutable timely capture | BLOCKED — 3 timestamp-timely Champion rows, none publication verified; source lineage uncertified |
| Same two-sided moneyline quotes ≤30min old at decision, risk assumptions and settlement | BLOCKED — receipt 29 current pairs, no eligible historical paired quotes or settlement |
| ≥200 unique matched games and ≥20 UTC days per sport, ≥90% paired coverage, ≥100 settled research bets/model and >=20 UTC days | BLOCKED — 0 qualifying matched games, paper settled wagers unknown |
| Paired whole-day 95% CI, two consecutive disjoint qualifying blocks with component and composite sustained superiority | BLOCKED — 0 blocks; paired intervals null |
| Explicit owner approval | Not requested; no eligible promotion |

The new cumulative scorecard is a dated local copy containing exact prior Dec24/26 run objects plus Dec27 entry; not overwrite, no reconstruction of Dec25. All six paired metrics and both weighted totals null, cumulative strict matched games 0, qualifying blocks 0, decision INELIGIBLE. Overlapping archive diagnostics not added across days. Testable appendix script emits local scorecard to stdout; handoff to Agent08 for immutable report commit and verified remote readback.

## 5. Exact original register task evidence (scoped; no register writes/no numerator certification)
| ID | Responsibility | Evidence status |
|---|---|---|
| 07.01 | Establish independent competition protocol | VERIFIED EXISTING — preregistered protocol exact blob unchanged; nine normalization tests passed |
| 07.02 | Validate Champion evidence | PASS SCOPED DIAGNOSTIC — 1118/1118 numerical match, 72 cross-checks; no strict contest certification |
| 07.03 | Validate Challenger evidence | BLOCKED — no authentic executable evidence, availability gate re-run exit2 |
| 07.04 | Establish identical comparison datasets | BLOCKED — zero common eligible pairs |
| 07.05 | Verify matching event and odds timestamps | PARTIAL — event/final/capture diagnostic checks; 0 proven timely publication; no matched historical odds |
| 07.06 | Validate statistical significance | PARTIAL — diagnostic whole-day bootstrap only; no head-to-head confidence interval |
| 07.07 | Maintain cumulative competition scorecard | LOCAL READY — exact prior history retained, dated copy; completion depends on verified coordinator remote readback |
| 07.08 | Identify superior model by sport | BLOCKED — no eligible paired sport cohort |
| 07.09 | Establish promotion and rollback evidence | PARTIAL — promotion gates preregistered; no qualifying blocks, promoted release/rollback proof or owner approval; no deployment |
| 07.10 | Submit independent promotion recommendation | RECOMMENDATION ISSUED — hold incumbent, no promotion; not superior-model certification; Agent08 acceptance pending |

## 6. Agent08 handoff / blockers & estimated remediation
1. Recover only authentic frozen model bytes and original digest, immutable creation/source/cutoff manifest and research ledger. Distinguish unavailable access from absent artifact. 30–60 minutes if actually located; otherwise no supported ETA. 1–2 hours offline compatible comparison after genuine archive and eligible common dataset recovered; no fit workaround.
2. Validate immutable, remotely published on-time lock evidence and canonical exact schedule/side/final append-only lineage; 1–3 hours engineering plus prospective evidence, no production mutations within competition role. Do not backdate or fabricate publication timestamps.
3. Retain timestamped two-sided actual prices available at same captured decision and research settlement under fixed rules; no paid calls, no historical guess, no private betting ledger. Time to prospective minimum sample unknown.
4. Diagnose NBA/NHL capture latency and truthful as-of feature availability on documented read-only cohorts; no model edits/fitting. Preserve Champ frozen, no switch without paired statistically supported superiority and separate explicit owner approval.
5. Agent08 receives local output for dated branch append and exact remote readback. Report-only handoff; no register edit, deployment, wager or production mutation made by Agent07.
