# Agent 06 — January 1, 2027 independent frozen Champion diagnostic v1.0

**Assignment and disposition:** independently execute frozen v1.6_raw replay, assess NBA/NHL and all five separate sport baselines, evaluate incremental receipt evidence, run the authorized separate supervised feedback layer and report to coordinator Agent08. Research only, 02:00–03:00 ET. No paid calls, wagers, production/ledger changes, original or replacement model fit, or promotion. Local evidence only; coordinator to publish and verify append-only remote commit. Original frozen competition score remains null.

## Exact inputs and independently reproduced model outputs

Main pinned `6373494f803c24038871e297bcfdfc84383a45c7` at 2027-01-01T07:02:42.875196+00:00; all four file bytes verified using Git blob SHA1 and SHA256. Forecast source generated 2027-01-01T06:32:15.020414+00:00, archive declared source latest 2026-12-01T03:00:00+00:00; declared cutoff is not independently certified training lineage. Frozen archive unchanged since prior day.
| Artifact | Git blob | SHA-256 |
|---|---|---|
| public/outcome_predictions.json | `3ecd61191e0e3ea31c6c53778e9c3341125b7137` | `ebf9b43930317a33e59d577c9db22569d0de5a45f371aa95dfdbd65d2abb9146` |
| public/historical_results.json | `92e4da06c97101079c5037d07b1931f1fe20e621` | `f1e79aec96233f73b10141b47737dfb39cafaf089e5ebd9a5d55b0d2f9b68fde` |
| models.zip | `3e2fc6142bf899b62d6f4d11f18c544c2d825815` | `60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338` |
| public/expanded_stats.json | `fcca5a3f67e662bad2829da5e244a992894f2085` | `2e37e9f73cc034398b14d6c74c86ef35e0242249a8ad7ce2ef03b8710465128f` |

Recorded probabilities **1,747/1,747** reproduced: 1,041 original and 706 archived observed locks; max absolute difference 2.22e−16, no mismatch. Separately executed exact archived first-receipt inputs: **284/284** reproduced at 1e−10 tolerance with max difference 2.22e−16, zero missing features/exclusions. All five exact sport models independently loaded; common eight recorded win-rate, raw margin and sample-count inputs, not shared sport fitting or advanced feature use.
| Sport | Model | Exact selected component SHA-256 |
|---|---|---|
| NBA | LR | `e20ce50dcdaa38e7b112b45d5983ee9e75e85b582af09fad123e3fbc54914258` |
| NHL | RF | `59c910a788bb719fde537298a02f66831d2b8a0cb2a75eec4f8b3be4007aaf2e` |
| NFL | RF | `9508107a9cfba482cd44ea12267f684c603032a0ad1db23ea871842f25588cb4` |
| NCAAF | RF | `1dc52e33bb60b62d7cf5b1333386f821a207501b21a24252f93e440b35d8ddf7` |
| NCAAB | RF | `0c13d4a68327cd72c247136958ef16cdcfae68a98c6f9b80fe785a0c2bdbb3a7` |

## Independent replay: original vs eligible observed-lock cohorts
Repository ESPN final records verified for exact schedule/team identity and score; no external scoreboard refetch. Original and eligible T−4h to T−1h observed captures are distinct, overlapping diagnostics, not verified strict out-of-sample competition. Accuracy direction threshold 0.5, ECE ten equal-width probability bins. Brier and log loss are home-win probabilities. Day-block CIs are descriptive, not proof of comparative superiority.
| Sport | Original correct/n (accuracy) | Brier | Log loss | ECE10 | Observed correct/n (accuracy) | Brier | Log loss | ECE10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NBA | 79/122 (64.75%) | 0.22669 | 0.64350 | 0.09537 | 52/86 (60.47%) | 0.23071 | 0.65215 | 0.11855 |
| NHL | 56/102 (54.90%) | 0.25151 | 0.69697 | 0.10495 | 47/83 (56.63%) | 0.24192 | 0.67663 | 0.09175 |
| NFL | 23/32 (71.88%) | 0.19096 | 0.55797 | 0.13336 | 21/28 (75.00%) | 0.17621 | 0.52073 | 0.17395 |
| NCAAF | 15/25 (60.00%) | 0.20830 | 0.60193 | 0.12828 | 14/21 (66.67%) | 0.19447 | 0.57288 | 0.14256 |
| NCAAB | 358/483 (74.12%) | 0.17712 | 0.52566 | 0.06425 | 246/342 (71.93%) | 0.18906 | 0.55362 | 0.04456 |
| Overall (descriptive only) | 531/764 (69.50%) | 0.19657 | 0.57120 | 0.05273 | 380/560 (67.86%) | 0.20285 | 0.58606 | 0.04488 |

Original +62 eligible, 37/62 correct; observed +61 eligible, 39/61 correct, no removals or prior p/label revision. New observed sports NBA6/9, NHL7/8, NFL1/1, NCAAF3/4, NCAAB22/39. Prior original 494/702 (70.37%), prior observed 341/499 (68.34%); changing cohort outcomes do not demonstrate model improvement, archive bytes unchanged.
Original dates 2026-12-16 to 2027-01-01 UTC (17 days); day-block 95% accuracy CI 66.03–73.52%. Observed dates 2026-12-18 to 2027-01-01 UTC (15 days); day-block 95% CI 62.92–72.90%. Same 560 events: original 374/560, observed 380/560; accuracy +1.07pp, 95% day-block CI −0.92 to +2.61pp, McNemar illustrative p=.345; Brier delta −.00385, log-loss delta −.00820. New identical 61 events original37 vs observed39; only 2 UTC days, no generalization claim. Neither comparison is between Challenger and Champion.
Raw archive 706 observed locks, 706 before recorded cutoff, 705 before actual T−60, 701 current T−60 capture policy; 41 timely confirmations (39 eligible diagnostic), 371 late, 294 missing, 58 after start (subset). **0** legacy-lock publications verified. New raw locks +64: 41 correct, 23 incorrect; 6 confirmed on time, 58 late, 0 publication verified. Exclusions observed: 113 outside window/policy, 24 unverified matched final or absent, 9 ungraded. Original: 28 unverified matched final, 1 score/tie, 248 ungraded. One unresolved schedule identity NCAAB 401911067; exact lookup required, no guessed team/identity join.
Current pregame export 243 forecasts/251 rows: NBA24/24, NHL24/24, NFL14/14, NCAAF7/7, NCAAB174/182 (8 insufficient team history). All published forecast model v1.6_raw; no verified V4 selections. Full slate visibility is separate from lock eligibility. No odds fields in archived model rows; ROI/drawdown unavailable, no wager execution.

### Confidence and sport-loss diagnosis
| Sport | Mean selected confidence | Observed acc | ≥70% correct/n | <60% correct/n |
|---|---:|---:|---:|---:|
| NBA | 61.46% | 60.47% | 12/14 | 24/43 |
| NHL | 56.49% | 56.63% | 0/0 | 36/64 |
| NFL | 70.15% | 75.00% | 13/16 | 7/10 |
| NCAAF | 62.10% | 66.67% | 3/3 | 5/10 |
| NCAAB | 70.82% | 71.93% | 128/157 | 48/77 |
NBA original54/86 versus observed52/86 same events; NHL47/83 vs47/83. NBA/NHL day-block intervals for Brier and log-loss difference versus fixed 50% cross zero. No new confidence thresholds or weights. NCAAB new 39-game cohort: 22/39 correct, Brier .25991, LL .72273. Home picks 31/39 (79.49%) vs actual home wins20/39 (51.28%); home picks17/31 correct, away5/8. High confidence ≥70% only8/15 correct (53.33%) against mean80.14% confidence, prior observed 224/303 (73.93%). This is home concentration/overconfidence evidence, not causal attribution; opponent tier, pace/four factors, roster and venue evidence must be obtained before independent NCAAB fit. No change to college production.

Four newly eligible NBA/NHL misses, independently tied to earlier exact pregame receipt (directions compare home-minus-away):
- NBA 401910230: Minnesota Timberwolves–Denver Nuggets (114–123); predicted Minnesota Timberwolves 66.07%, actual Denver Nuggets. Outcome-consistent directions: last5_win_pct_diff, last10_win_pct_diff, venue_splits_diff. Published 2026-12-31T17:31:19.899651+00:00; legacy confirmation 2026-12-31T20:16:11.439496+00:00, legacy publication false.
- NBA 401910233: Oklahoma City Thunder–Miami Heat (114–109); predicted Miami Heat 50.30%, actual Oklahoma City Thunder. Outcome-consistent directions: last5_win_pct_diff, last10_win_pct_diff, venue_splits_diff, basketball_raw_margin_diff. Published 2026-12-31T21:02:50.601097+00:00; legacy confirmation 2027-01-01T00:01:13.052553+00:00, legacy publication false.
- NBA 401910234: Phoenix Suns–New York Knicks (121–102); predicted New York Knicks 50.56%, actual Phoenix Suns. Outcome-consistent directions: last5_win_pct_diff, last10_win_pct_diff, venue_splits_diff. Published 2026-12-31T22:32:27.251864+00:00; legacy confirmation 2027-01-01T00:46:10.603738+00:00, legacy publication false.
- NHL 401893041: Dallas Stars–New York Rangers (4–5); predicted Dallas Stars 50.77%, actual New York Rangers. Outcome-consistent directions: last5_win_pct_diff, last10_win_pct_diff. Published 2026-12-31T22:32:27.251864+00:00; legacy confirmation 2027-01-01T00:46:10.603738+00:00, legacy publication false.
Rest tied on all four losses; H2H not eligible. Three NBA misses had recent form+venue direction opposed to pick; NHL Dallas loss recent form opposed, venue/raw goal margin favored Dallas. This supports independent feature testing, not causal or fitted prediction claims. Actual team/score assertions are repository finals, not separate external verification.

## Separate receipt-published diagnostics (not the legacy lock cohort)
Manifest append from 166 to **201** successful backend receipt/snapshot pairs (35 new), prior evidence unchanged; 402/402 Git blobs and gzip receipt SHA-256 verified. First16 new job metadata via direct public GitHub API, remaining19 HTTP403 resolved by connected GitHub job and run fetch; all35 actual successful job logs exact timestamped VERIFIED_DURABLE_RESEARCH_RECEIPT markers. No historical log sweep. 288 eligible first-published events, 284 matched labels, 3 pending and 1 conflicting quarantined; 223 prior records unchanged, +61 current eligible (exact same event/label and probabilities within 1e−10 as new observed locks; no pooling). All matched first-published rows have exact earlier expanded snapshots; provider internal lineage still uncertified.
Manifest SHA-256 `daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564`; source SHA-256 `dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1`. Observed as-of 2027-01-01T07:06:51+00:00 (02:06:51 ET).
| Sport | Receipt correct/n (accuracy) | Brier | Log loss | ECE10 | Day-block 95% accuracy CI | Games UTC first–last |
|---|---:|---:|---:|---:|---|---|
| NBA | 35/51 (68.63%) | 0.21205 | 0.61308 | 0.20870 | 48.78%–80.43% | 2026-12-25–2027-01-01 |
| NHL | 31/49 (63.27%) | 0.23605 | 0.66456 | 0.10798 | 45.00%–77.47% | 2026-12-26–2027-01-01 |
| NFL | 8/14 (57.14%) | 0.21422 | 0.60055 | 0.26293 | 46.67%–100.00% | 2026-12-26–2027-01-01 |
| NCAAF | 12/17 (70.59%) | 0.19199 | 0.57003 | 0.14110 | 46.15%–90.91% | 2026-12-26–2027-01-01 |
| NCAAB | 110/153 (71.90%) | 0.18949 | 0.55202 | 0.08057 | 60.80%–85.71% | 2026-12-28–2027-01-01 |

Five independent feature-direction diagnostics on exact non-tied subsets (direction correct/n vs frozen Champion on same subset; not a probability model or new coefficients; baseline subset Brier/log loss recorded in JSON).
| Sport | Last5 | Last10 | Rest | Venue | Sport raw margin | H2H min3 |
|---|---|---|---|---|---|---|
| NBA | 31/37 vs 25/37 | 34/42 vs 28/42 | 25/41 vs 31/41 | 40/51 vs 35/51 | 36/51 vs 35/51 | 0 |
| NHL | 20/41 vs 27/41 | 24/41 vs 27/41 | 16/33 vs 22/33 | 30/47 vs 30/47 | 26/49 vs 31/49 | 0 |
| NFL | 7/10 vs 7/10 | 6/11 vs 7/11 | 7/10 vs 5/10 | 7/14 vs 8/14 | 10/14 vs 8/14 | 0 |
| NCAAF | 5/14 vs 11/14 | 7/15 vs 10/15 | 4/17 vs 12/17 | N/A | 9/17 vs 12/17 | 0 |
| NCAAB | 73/115 vs 83/115 | 90/131 vs 95/131 | 72/149 vs 106/149 | 104/151 vs 108/151 | 101/153 vs 110/153 | 0 |
NBA form and venue outperform direction on exact respective available subsets; NHL recent/rest/raw margin worse, venue ties; no common weights. NFL very small and NCAAF measured directions underperform; NCAAB all individually measured directions underperform. H2H any coverage NBA5, NHL4, other leagues0, max prior one and min3 zero: zero eligible H2H model contribution across leagues. Do not infer improvement from these exploratory directional checks, no fitted ablation, no uncalibrated feature Brier/log loss guessed.
Unavailable/zero-weight sport-specific requested inputs:
- **NBA:** pace, opponent-adjusted efficiency, effective field goal rate, turnover rate, offensive rebounding rate, free-throw rate, lineup/minutes/injury availability, travel/back-to-back detail.
- **NHL:** five-on-five xG, shot quality/volume, starting goalie, GSAx/save quality, PP/PK, travel.
- **NFL:** EPA/play, success rate, QB efficiency/availability, pressure/sacks, turnovers, explosive plays, special teams, weather.
- **NCAAF:** opponent-adjusted efficiency/EPA, success/explosiveness, schedule/conference strength, QB/roster availability, bowl opt-outs/transfers, coaching context.
- **NCAAB:** opponent-adjusted efficiency, effective field goal rate, turnover rate, offensive rebounding rate, free throw rate, tempo, opponent tier, roster availability.

## Authorized supervised feedback (separate research only)
Pinned standard-library script executed as-of actual UTC; 24-hour final-label embargo; minimum200 per sport/model SHA and ≥30 each class. Zero model fits, no coefficients or paired calibrated results. Deficits below are actual label thresholds, not ETAs based on assumed cadence.
| Sport | Matched | Eligible after embargo | Home/away classes | Further count labels | Further home/away class labels | Status |
|---|---:|---:|---:|---:|---:|---|
| NBA | 51 | 42 | 27/15 | 158 | 3/15 | NO FIT |
| NHL | 49 | 41 | 27/14 | 159 | 3/16 | NO FIT |
| NFL | 14 | 13 | 7/6 | 187 | 23/24 | NO FIT |
| NCAAF | 17 | 13 | 7/6 | 187 | 23/24 | NO FIT |
| NCAAB | 153 | 114 | 84/30 | 86 | 0/0 | NO FIT |
Quality audit on repeated occurrences (not independent games): 33,634 observation-window rejects, 416 publication-after-cutoff; 5,417 missing cutoff occurrences across 67 IDs (NCAAB UNAVAILABLE/NO_LOCK; not defects in eligible locks), 84,822 missing-home-ID label occurrences across 422 stable identifiers. Stable team IDs and exact dated publication proof required; never guess joins or lower gates.

## Replacement V4 backend observation — separate from missing original frozen model
Actual backend run 53100944503/job 164433583342, fresh log 06:32:52Z, restored Dec28 replacement key, generated 06:32:47Z, TRACK_ONLY, production UNCHANGED, selected 0, ledger rows319. No new paired outcomes; same 109 (13 NBA,18 NHL,1 NFL,5 NCAAF,72 NCAAB). Actual aggregate source only, not independent row-level paired replay; exact original frozen hash/cutoff and shared event/price inputs missing. Do not substitute TORCH or current replacement for original.
| Sport | Paired games | Champion accuracy/Brier/LL | Replacement accuracy/Brier/LL |
|---|---:|---|---|
| NBA | 13 | 76.92% / 0.1853 / 0.5566 | 69.23% / 0.2010 / 0.5849 |
| NHL | 18 | 61.11% / 0.2377 / 0.6678 | 55.56% / 0.3051 / 0.8232 |
| NFL | 1 | 100.00% / 0.0088 / 0.0985 | 100.00% / 0.0862 / 0.3476 |
| NCAAF | 5 | 60.00% / 0.2282 / 0.6480 | 40.00% / 0.3091 / 0.8232 |
| NCAAB | 72 | 83.33% / 0.1232 / 0.3894 | 81.94% / 0.1091 / 0.3522 |
No promotion gates passed. NBA/NHL trial requested by owner remains only separately authorized TRACK_ONLY; current backend observed zero selections. Agent08 owns read-only acceptance/implementation review. No change to NFL/NCAA. No official competition paired metric or score.

## Exact actual execution and reproducibility (35 distinct passing tests)
Run commands from dated role06 directory, with prior immutable Dec31 evidence read-only. Source pin checks and log collection commands used public refs and actual successful connector calls, no mutations. Original frozen model never fitted or modified.
```sh
python champion_replay.py ../inputs/models.zip ../inputs/outcome_predictions.json ../inputs/historical_results.json > champion_replay_actual.json
python snapshot_diagnostics.py ../../dec31/inputs/outcome_predictions.json ../inputs/outcome_predictions.json ../inputs/historical_results.json > snapshot_diagnostic_result.json
python error_diagnostic.py champion_replay_actual.json ../inputs/outcome_predictions.json > error_diagnostic_result.json
python incremental_diagnostic.py ../../dec31/agent06/champion_replay_actual.json champion_replay_actual.json ../../dec31/inputs/outcome_predictions.json ../inputs/outcome_predictions.json > incremental_diagnostic_result.json
python test_champion_evidence.py
python supervised_feedback.py --self-test
python test_matchup_receipt_diagnostic.py
python collect_fresh_runs.py
# Connected GitHub read-only run metadata, jobs and actual successful job log retrieval for new runs
python build_fresh_manifest.py
python verify_feedback_archive.py feedback_manifest_2027-01-01.json archive_cache feedback_archive_validation.json
python supervised_feedback.py --manifest feedback_manifest_2027-01-01.json --cache archive_cache --inspect --output feedback_inspect.json
python supervised_feedback.py --manifest feedback_manifest_2027-01-01.json --cache archive_cache --as-of 2027-01-01T07:06:51Z --output feedback_result.json
python matchup_receipt_diagnostic.py feedback_manifest_2027-01-01.json archive_cache 2027-01-01T07:06:51Z matchup_receipt_diagnostic_result.json
python receipt_frozen_replay.py feedback_manifest_2027-01-01.json archive_cache ../inputs/models.zip 2027-01-01T07:06:51Z receipt_frozen_replay_result.json
python feedback_quality_diagnostic.py feedback_manifest_2027-01-01.json archive_cache feedback_quality_diagnostic_result.json
python feedback_cutoff_status.py feedback_manifest_2027-01-01.json archive_cache feedback_cutoff_status.json
python receipt_incremental_diagnostic.py ../../dec31/agent06/matchup_receipt_diagnostic_result.json matchup_receipt_diagnostic_result.json ../../dec31/agent06/champion_replay_actual.json champion_replay_actual.json ../inputs/outcome_predictions.json feedback_result.json receipt_incremental_diagnostic_result.json
python test_receipt_incremental_diagnostic.py
python ncaab_bias_diagnostic.py ../../dec31/agent06/champion_replay_actual.json champion_replay_actual.json ../../dec31/agent06/matchup_receipt_diagnostic_result.json matchup_receipt_diagnostic_result.json ncaab_bias_diagnostic_result.json
python test_ncaab_bias_diagnostic.py
python report_compact.py
python create_report.py
```
12 Champion regression, 9 pinned feedback self-tests, 6 matchup, 6 incremental receipt and 2 NCAAB checks all passed. NCAAB test file resource warning corrected and re-executed; no test result changed. Date/hash fixture updated for Jan1; previous artifacts unchanged. Backend 99 tests observed in job log are NOT counted as our own tests. Separate agent07 to independently rerun/validate. Compact machine output champion_metrics.json includes per-sport calibration bins and uncertainty; full raw replay and receipt rows provided for exact review.

## Register evidence, blockers, ETA, handoff to Agent08
- 06.01/06.02: executable frozen reproduction and scoped baseline verified, not a strict historical walk-forward training lineage claim.
- 06.03/06.04: partial NBA/NHL loss analysis and sport feature directions, raw feature lineage/advanced inputs missing; NCAAB overconfidence flagged separately.
- 06.05/06.06: observed, original and verified public receipt cohort Brier/log loss computed. No shared weights across leagues.
- 06.07: per-sport ECE, calibration bins, embargo/class gate verified; no fit. Exact deficits above.
- 06.08: blocked, no same-event timestamped verified prices and common risk assumptions, ROI/drawdown not estimated.
- 06.09: per-sport confidence segments executed; no thresholds changed.
- 06.10: local completed dated handoff for Agent08; remote commit/readback required from coordinator. Old register labels not newly certified closure.
**Actionable next steps:** archive actual forecast before T−60 and confirm publication at capture; repair stable team IDs in historic public feed without guessing; collect timestamped separate five-sport schema fields and pregame odds/provenance; after those inputs available, 1–3 analyst hours to audit actual source and prepare distinct per-sport no-fit ablations, contingent on data. Feedback label gate completion depends on actual game/label cadence and 24h embargo, do not promise time. Recover original frozen Challenger valid package/hash/cutoff and matched events/odds before official competition; blocked, no recovery ETA. Agent07 to validate, no official score and no promotion. No production writes, paid subscriptions, private ledger or wagers.
