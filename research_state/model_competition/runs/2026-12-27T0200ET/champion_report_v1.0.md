# Agent 06 — Frozen Champion v1.6_raw independent diagnostic (December 27, 2026 ET, v1.0)

**Assignment**: Independently reproduce unchanged frozen Champion forecasts for the newly changed archive, diagnose performance by sport and recommend evidence-based improvements without altering the production model. **Result: 1,118/1,118 probability matches; diagnostic baseline generated; strict paired competition remains blocked.** This report and executables are read-only with respect to production.

## Input pins, reproducible operations and checks actually executed

Pinned main [f22e7108a1f217966050b552fe39add1dd03bddf](https://github.com/edubcnb-blip/quantnotpruvate/commit/f22e7108a1f217966050b552fe39add1dd03bddf). Outcome generated 2026-12-27 06:01:57 UTC (01:01:57 ET), historical finals 06:02:12 UTC. All three local input Git blob IDs compared exactly against GitHub file retrieval. The model archive blob matches the Dec26 pin, so reused source bytes instead of downloading/retraining. Both data blobs changed and were fetched from the exact new pin and verified byte-for-byte by Git SHA. All three SHA-256 checks passed:

| Input | SHA-256 | Git blob SHA |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| public/outcome_predictions.json | 50398bca5f1b834b57c81382ceb4219c21fedec68e891a74e871c11b6bb2a9ef | 6025eb697fb6b337abf0bcd4480568d1e9d17ec9 |
| public/historical_results.json | cb1ff83ef58712c92ccff23e5b135387d913413be011b439701bc824501a7ef4 | eaa4b262f50f0adb574fd49c07e62cc328277d33 |

Declared cutoff 2026-12-01 03:00 UTC, `v1.6_raw`, TRACK_ONLY, production_certified=false and calibrated=false: no proof of original training-source completeness or exact point-in-time feature availability. Conservative frozen source cutoff plus 24-hour embargo checked, original forecasts separately, exact start/event/side/score binary grade checks, and explicit T−4h through T−60m observed-lock requirement. Historical finals from pinned repo ESPN scoreboard records, not independent origin refetch. No model training/fitting, paid provider requests, wager/ledger reads, deploy or main mutation.

Commands executed locally in `dec27/agent06/` with actual pinned input files:

```bash
sha256sum inputs/*
git hash-object inputs/*
python -m py_compile champion_replay.py error_diagnostic.py snapshot_diagnostics.py
python champion_replay.py inputs/models.zip inputs/outcome_predictions.json inputs/historical_results.json > champion_replay_actual.json
python error_diagnostic.py champion_replay_actual.json inputs/outcome_predictions.json > error_diagnostic_result.json
python snapshot_diagnostics.py ../../dec26/agent06/inputs/outcome_predictions.json inputs/outcome_predictions.json inputs/historical_results.json > snapshot_diagnostic_result.json
python -m py_compile incremental_diagnostic.py
python incremental_diagnostic.py ../../dec26/agent06/champion_replay_actual.json champion_replay_actual.json ../../dec26/agent06/inputs/outcome_predictions.json inputs/outcome_predictions.json > incremental_diagnostic_result.json
```

Four scripts compiled and executed successfully. 674/674 original plus 444/444 archived locked probabilities reproduced at tolerance 1e−10; max error 2.22e−16 for each cohort. No duplicate exact event identities in original, locked or 592 historical final records. 1,118 records are not 1,118 unique games. Previous replay's local SHA-256 88af4de27f30181cf7965a26a8b6ad9661774802e6141956794844c1c68df133 matches the [Dec26 immutable manifest](https://github.com/edubcnb-blip/quantnotpruvate/blob/da70cc2c078c83ce8550cdfbae1c2a45486d32cc/research_state/model_competition/runs/2026-12-26T0200ET/manifest_v1.0.json); previous outcome SHA-256 b8d3173fd4397a818dea132b860500d6be2b5ce220e9778e61b7727719266dfb. No prior evidence overwritten. All current output/script hashes in `champion_metrics.json`. For later reproducibility retrieve the pinned Git blobs by recorded commit and compare full SHA-256 before loading trusted frozen joblib archive; Python numpy, pandas, scikit-learn, joblib needed.

## Current snapshot and lock eligibility

183 prediction records: **140 RESEARCH_FORECAST** (NBA25, NFL10, NHL25, NCAAB75, NCAAF5), 43 NCAAB unavailable due insufficient team history. Snapshot is about 61 minutes old at 02:03 ET independent role check, not a live availability claim.

444 archive lock records: all before recorded cutoff, 443 before actual T−60, 439 current T−60 policy, five legacy cutoffs. 147 late, 294 no confirmation, 58 confirmed after game start. New positive time-proof finding since Dec26: **3 ordered timestamp confirmations** with prediction ≤ observation ≤ confirmation ≤ cutoff ≤ actual T−60. These are three diagnostically accepted games, 1/3 correct, all publication_verified=false. Three exact source IDs: NBA 401910188 INCORRECT, NCAAF 401874419 INCORRECT, NBA 401910194 CORRECT. No publication_verified true in entire source; strict immutability/training/features/market/settlement proof remains absent, so 0 strict competition observations. Never describe 3 raw time-valid confirmations as strict verified locks.

No odds/price/quote/bookmaker/stake fields in archived original/lock result rows; historical ROI and drawdown cannot be computed. Future snapshot quote totals would not establish contemporaneous settled prices. No inferred odds, no private ledger, no wager.

## Same-protocol observed diagnostic metrics

| Sport | Original accepted correct/n (acc.) | Observed locked correct/n (acc.) | Lock log loss | Lock Brier | Lock 10-bin ECE |
|---|---:|---:|---:|---:|---:|
| NBA | 50/82 (60.98%) | 23/46 (50.00%) | .710927 | .258938 | .123125 |
| NFL | 16/21 (76.19%) | 14/17 (82.35%) | .505228 | .166749 | .215407 |
| NHL | 33/64 (51.56%) | 22/45 (48.89%) | .690732 | .248827 | .146674 |
| NCAAB | 247/327 (75.54%) | 135/188 (71.81%) | .555603 | .189104 | .047671 |
| NCAAF | 8/13 (61.54%) | 5/9 (55.56%) | .627405 | .221481 | .176328 |
| All (descriptive only) | 354/507 (69.82%) | 199/305 (65.25%) | .598277 | .208158 | .048800 |

Original aggregate log loss .565834, Brier .194067, ECE .051669, covering 12 UTC dates. Observed lock cohort 10 UTC dates, overall day-block percentile 95% accuracy interval 59.48–73.06%, log loss .541075–.640431, Brier .182947–.226852 (10,000 fixed-seed 20261224 bootstrap). Published archive binary result rows 362/520 original and 292/430 locked cover a broader group and cannot substitute for the diagnostic. Original exclusions after replay: 154 nonbinary, 1 score mismatch/tie, 12 unverified final identity. Lock exclusions: 113 outside capture window/policy, 12 unverified matched final identity/absence, 14 nonbinary. No strict eligible sport or block; no paired score.

### Incremental evidence (only newly eligible events since verified Dec26)

- Original diagnostic 479→507, 28 added, all 479 common p/y unchanged, zero removed. Added 16/28 correct (57.14%), LL .715701, Brier .260776.
- Observed lock diagnostic 277→305, 28 added, all 277 common p/y unchanged, zero removed. Added 15/28 correct (53.57%), LL .699639, Brier .253094.
- Newly eligible exact same events: 16 correct original→15 correct observed lock (−3.57pp); one improved, two worsened, two UTC days only. Not independent evidence of model deterioration or a statistically robust block. New NBA 5/9, NFL 1/3, NHL 6/11 (original 7/11), NCAAF 3/5, NCAAB none. Prior all-sample aggregates overlap and must not be pooled as new games.
- Full same-event original vs observed lock 198/305→199/305, +0.328pp, 95% game-day-bootstrap delta −1.592 to +1.531pp; LL delta −.007016, Brier delta −.003187. Illustrative McNemar p=1.0, not competing models. NBA same-set 25→23 (−4.35 pp; CI crosses zero), NHL 24→22 (−4.44 pp; upper CI at 0).
- No overlapping raw probability or p/y changes, no removals. 83 new original raw records all pending. 26 new locked raw records, 15 correct/11 incorrect; two old pending locked rows now incorrect; 16 old pending originals correct and 12 incorrect. Zero newly decided→pending. Twelve previously unverified original schedule identities remain quarantined with prior result metadata; never force old grades. This is a schedule/final evidence task, not a model edit.

### Confidence and performance diagnosis

| Observed lock confidence band | Correct/n | Actual accuracy |
|---|---:|---:|
| .50–<.60 | 59/109 | 54.13% |
| .60–<.70 | 54/91 | 59.34% |
| .70–<.80 | 37/52 | 71.15% |
| .80–<.90 | 32/36 | 88.89% |
| .90–1.00 | 17/17 | 100.00% |

Confidence is maximum predicted side probability. Strongest bands small and sport-skewed; no selection threshold recommended as a wager policy. ECE is ten fixed-width bins of home win probability (not a fitted calibration model or proof of generalization). Overall distribution heavily weighted toward NCAAB (188/305). Daily chronological diagnostics available; no refitting or purported new walk-forward validation.

- NBA observed cohort 23/46: confidence 62.02% vs accuracy 50.00% (+12.02pp gap). Near coin 10/21, high-confidence ≥70% 6/8; latter too few to certify a policy. LL .7109/Brier .25894 worse than fixed 0.5 no-skill (.6931/.25). Day-block paired loss differences vs fixed 0.5 include zero. Home pick rate 54.35% vs actual 43.48%, investigate potential bias and source/availability timing, not proven cause.
- NHL observed cohort 22/45: confidence 56.88% vs accuracy 48.89% (+7.99pp). Near coin 14/32, zero ≥70%. LL .6907/Brier .24883 just better than fixed 0.5, with intervals including zero; no significant advantage. Home pick rate 44.44% vs actual 64.44%; investigate possible venue imbalance and time-stamped goalie, lineup, rest and travel. NBA/NHL combined 46 errors across 91 games.
- Existing features fixed eight values (home/away win rate, average margin, differences, sample counts). Independently timestamped injury, lineup, travel, goalie, late roster and source-availability history absent. These are hypotheses, not causal proof. No tuning or retrospective leverage on holdout data.

## Exact register handoff — task-specific evidence, not total-register certification

Register source labels preserved as historical inputs. Scoped diagnostic verified means reproducibly computed archived research evidence, NOT strict market-ready certification. No register modification from role06.

| ID | Original source status | Dec27 evidence classification |
|---|---|---|
| 06.01 | Complete | VERIFIED_DIAGNOSTIC — 1,118/1,118 frozen forecast probabilities reproduced. |
| 06.02 | Complete | VERIFIED_DIAGNOSTIC — separate 507 original and 305 observed-lock baselines, per sport/date. |
| 06.03 | Open | PARTIAL_DIAGNOSED — NBA weakness evidence above; causal proof pending actual feature availability. |
| 06.04 | Open | PARTIAL_DIAGNOSED — NHL weakness evidence above; causal proof pending time-stamped team/goalie context. |
| 06.05 | Open | VERIFIED_DIAGNOSTIC — Brier all five sports, original/observed locks. |
| 06.06 | Open | VERIFIED_DIAGNOSTIC — log loss all five sports, original/observed locks. |
| 06.07 | Open | PARTIAL — reliability bins/ECE measured, no certified calibration on strictly eligible out-of-sample evidence. |
| 06.08 | Open | BLOCKED — no verified historical decision-time prices/settlement evidence. |
| 06.09 | Open | VERIFIED_DIAGNOSTIC — five confidence bands, per-sport high/near-coin rates; no validated wagering threshold. |
| 06.10 | Partial | READY_FOR_APPEND — local executable/report output sent to Agent08; remote append/readback required for current-day verified publication. |

## Direct blockers and next steps

1. Preserve frozen hash and immutable prior records. P0 publication proof: Agent03/08 verify durable exact event/side/start capture and actual publication timestamp with clock order, no retroactive confirmation. 3 raw on-time rows but zero verified publication. 1–3h engineering plus prospective evidence; elapsed data collection not guaranteed.
2. P0 schedule identity: 12 prior quarantined originals still unresolved; preserve honest PENDING until official schedule/side reconciliation with source stamps. 1–2h diagnosis after provenance accessible plus prospective validation; do not force grade.
3. P1 NBA/NHL: 2–4h investigation after legitimate time-stamped pre-event contexts accessible. Predeclare common rows and no-skill/venue stratification before analysis, no fitting, no threshold tuning on holdout. Evaluate new chronological independent cohorts only when verified feature timestamps and comparable wagers exist.
4. P1 source/price/cutoff proof, valid frozen Challenger, paired events, verified identical decision timestamp and odds, settlement and protocol sample minimums (same sport ≥200 paired events, ≥20 game days, ≥90% paired opportunity coverage, ≥100 settled research tickets and two non-overlapping blocks). ETA unavailable without the prerequisites; 1–2h independent replay/validation once supplied. 
5. All official paired Champion log loss, Brier, ROI, accuracy, calibration, drawdown and weighted total remain null. No paired Challenger model/lineage verified here, no ranking or promotion. Owner approval and sustained statistically credible superiority both required. Champion unchanged.

Agent06 completed independent check prior to 03:00 ET; Agent07 to rerun and independently validate; Agent08 owns append-only publication/readback on the report branch. No production actions taken.
