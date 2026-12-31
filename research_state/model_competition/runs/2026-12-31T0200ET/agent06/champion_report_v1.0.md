# Agent 06 — Dec 31, 2026, independent frozen Champion diagnostic v1.0

Role assignment: independently replay Champion, diagnose each sport and improve research evidence without altering either frozen model. Scope: 02:00–03:00 ET; public research/TRACK_ONLY, no paid API, private ledger, model/production changes or wager execution. All completed files are local dated evidence; remote publication/readback remains Agent 08 coordinator's duty.

## Actual execution and provenance

Single pinned main `fbdbf1f8b089e9b533d50e03098f507f620d914b` (07:03:49Z); source generated 2026-12-31T06:46:59.912768Z, declared model source-latest 2026-12-01T03:00Z (not certified original training provenance).

| Artifact | Git blob | SHA-256 |
|---|---|---|
| Frozen v1.6_raw models.zip | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 |
| outcome_predictions.json | 4695ba36f0b4ed70c0d101fe4558af28982fc3ff | 7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842 |
| historical_results.json | db2473ad2f8745bfd16feac962664f7290bb4627 | cb232b3b0ba42b37216e7c3acb3ba6632d3e7dba7b8901559f591480b98e9922 |
| expanded_stats.json | a637a6453a4957d5cbf7a897f000cdede4038681 | 1d34a5f033d07d094b39e6435f9e945808d3e2756e8189b4b8ba6b64cb5556d7 |

Verified raw frozen model predicts 990/990 originals and 642/642 observed locks (1,632/1,632; max p reproduction error 3.33e-16). Prior model archive hash unchanged. Each sport component independently identified, no observations pooled/fits:

| Sport | Champion model | Hash of exact selected component |
|---|---|---|
| NBA | LR | e20ce50dcdaa38e7b112b45d5983ee9e75e85b582af09fad123e3fbc54914258 |
| NHL | RF | 59c910a788bb719fde537298a02f66831d2b8a0cb2a75eec4f8b3be4007aaf2e |
| NFL | RF | 9508107a9cfba482cd44ea12267f684c603032a0ad1db23ea871842f25588cb4 |
| NCAAF | RF | 1dc52e33bb60b62d7cf5b1333386f821a207501b21a24252f93e440b35d8ddf7 |
| NCAAB | RF | 0c13d4a68327cd72c247136958ef16cdcfae68a98c6f9b80fe785a0c2bdbb3a7 |

The five existing artifacts share eight recorded win-rate/margin/sample inputs (not sport-specific advanced features). Current independent sport schemas/feature coverage are researched below; no new model coefficients.

Commands executed from role06 directory:
```sh
python champion_replay.py ../inputs/models.zip ../inputs/outcome_predictions.json ../inputs/historical_results.json > champion_replay_actual.json
python error_diagnostic.py champion_replay_actual.json ../inputs/outcome_predictions.json > error_diagnostic_result.json
python snapshot_diagnostics.py ../../dec30/inputs/outcome_predictions.json ../inputs/outcome_predictions.json ../inputs/historical_results.json > snapshot_diagnostic_result.json
python incremental_diagnostic.py ../../dec30/agent06/champion_replay_actual.json champion_replay_actual.json ../../dec30/inputs/outcome_predictions.json ../inputs/outcome_predictions.json > incremental_diagnostic_result.json
python test_champion_evidence.py
python supervised_feedback.py --self-test
python collect_fresh_runs.py
python collect_missing_jobs.py
python build_fresh_manifest.py
python verify_feedback_archive.py feedback_manifest_2026-12-31.json archive_cache feedback_archive_validation.json
python supervised_feedback.py --manifest feedback_manifest_2026-12-31.json --cache archive_cache --inspect --output feedback_inspect.json
python supervised_feedback.py --manifest feedback_manifest_2026-12-31.json --cache archive_cache --as-of 2026-12-31T07:08:18Z --output feedback_result.json
python matchup_receipt_diagnostic.py feedback_manifest_2026-12-31.json archive_cache 2026-12-31T07:08:18Z matchup_receipt_diagnostic_result.json
python feedback_quality_diagnostic.py feedback_manifest_2026-12-31.json archive_cache feedback_quality_diagnostic_result.json
python feedback_cutoff_status.py feedback_manifest_2026-12-31.json archive_cache feedback_cutoff_status.json
python test_matchup_receipt_diagnostic.py
python receipt_incremental_diagnostic.py ../../dec30/agent06/matchup_receipt_diagnostic_result.json matchup_receipt_diagnostic_result.json ../../dec30/agent06/champion_replay_actual.json champion_replay_actual.json ../inputs/outcome_predictions.json feedback_result.json receipt_incremental_diagnostic_result.json
python test_receipt_incremental_diagnostic.py
python -m py_compile *.py
```
12/12 Champion frozen evidence tests, 9/9 pinned feedback self-tests, 6/6 matchup tests, 6/6 new incremental receipt checks (33 distinct tests). Initial 6 stale Dec30 fixture assertions failed closed before current-date pins/assertions updated; no prior data/model edits. One initial bitwise cross-serialization p check failed for 4/57 rows (max 1.11e-16) then verified identity/label equality and preregistered p tolerance 1e-10. One classifier command had extraneous as-of CLI arg; corrected and rerun. Initial manifest key/date discovery corrected; actual receipt paths read from pinned tree, not assumed UTC date. Logs accepted only from actual successful jobs. No model change.

## Historical observed-lock diagnostic (not strict competition)

Final identities, scores and times from pinned repo's public ESPN final records, no independent scoreboard refetch. Original and observed T−4h to T−1h forecast locks are distinct cohorts. Lower Brier/log loss/ECE is better.

| Sport | Original correct/n | Acc | Brier | Log loss | ECE10 | Observed lock correct/n | Acc | Brier | Log loss | ECE10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NBA | 73/113 | 64.60% | 0.2297 | 0.6498 | 0.0904 | 46/77 | 59.74% | 0.2359 | 0.6632 | 0.1207 |
| NHL | 50/94 | 53.19% | 0.2541 | 0.7024 | 0.1326 | 40/75 | 53.33% | 0.2470 | 0.6870 | 0.1155 |
| NFL | 22/31 | 70.97% | 0.1969 | 0.5735 | 0.1353 | 20/27 | 74.07% | 0.1825 | 0.5372 | 0.1777 |
| NCAAF | 12/21 | 57.14% | 0.2178 | 0.6222 | 0.1249 | 11/17 | 64.71% | 0.2027 | 0.5904 | 0.1119 |
| NCAAB | 337/443 | 76.07% | 0.1683 | 0.5051 | 0.0673 | 224/303 | 73.93% | 0.1799 | 0.5318 | 0.0512 |
| Overall | 494/702 | 70.37% | 0.1924 | 0.5613 | 0.0540 | 341/499 | 68.34% | 0.1996 | 0.5777 | 0.0581 |

Original Dec16–31 (16 UTC days), 95% day-block accuracy interval 66.67–74.26%; observed Dec18–31 (14 days), 62.82–73.70%. Exactly +57 original and +57 observed settled rows, old probabilities/labels unchanged, zero removals; new observed 41/57 71.93% vs original 40/57. Sport: NBA 5/6 (83.33%), NHL 4/5 (80%), NFL 0, NCAAF 3/3 (100%), NCAAB 29/43 (67.44%). Identical frozen model; improvement in cumulative cohort is not model improvement.

Same 499 events: original 337/499 vs observed 341/499, +0.80pp (95% day-block CI −0.99 to +2.42pp), Brier delta −0.00299, log-loss delta −0.00643. In NBA 48→46/77 and NHL 41→40/75; both differences uncertain. NBA 61.33% mean confidence vs 59.74% accuracy; <60% 23/40 and ≥70% 10/12. NHL 56.49% mean confidence vs 53.33% accuracy; <60% 30/57, ≥70% zero. Home picks 35/75 vs actual home winners 46/75 NHL. Coin-reference Brier/log-loss CIs contain zero both leagues (not demonstrated advantage; see JSON). Do not adopt arbitrary confidence thresholds.

Raw locks 642; 642 before recorded cutoff, 641 before actual T−60, 637 current T−60 policy; 35 ordered timely confirmations (34 graded eligible), 313 late, 294 missing, 58 after start (subset). Publications marked verified: zero in legacy lock feed. Strict official competition count remains zero. Original exclusions: 25 identity/absent, 1 tie/score mismatch, 262 ungraded. Observed exclusions: 113 window/policy, 21 identity/absent, 9 ungraded. Original forecast row increase +168 new pending; observed +58 rows, 57 graded +1 pending. Full slate 270 rows, 256 forecasts, 14 NCAAB unavailable (insufficient history); no recommendation to promote. No contemporaneous odds fields, so ROI/drawdown unavailable. No price/risk assumptions invented.

## New daily NBA/NHL errors, verified archived circumstances

New NBA and NHL losses are both low confidence; not causal conclusions:
- NBA Phoenix Suns–Philadelphia 76ers (401910223): picked Philadelphia 53.65%, Phoenix won 123–117. Recorded first receipt before cutoff had Phoenix last10 win rate +20pp and 25h more rest, both directions consistent with actual winner; venue/raw margin favored Philadelphia, last5 tied. Actual frozen Champion omitted recent form/rest, but one result cannot justify new weights.
- NHL Vancouver Canucks–Seattle Kraken (401893033): selected Seattle 58.93%, Vancouver won 3–1. Verified first receipt showed Vancouver +24.1h rest while last10, venue and raw goal margin favored Seattle; last5 tied. No goalie/xG data to diagnose mechanism; longer rest did not predict broader NHL outcomes reliably.
Both actual legacy lock confirmation times missed their cutoffs; separate earlier receipt verified the recorded probabilities. Full exact IDs/scores, UTC clocks, source paths and features in receipt_incremental_diagnostic_result.json.

## Separate receipt research: independent five-sport diagnostics (no fit)

166/166 actual receipt/gzip pairs verified (332 Git blob SHAs and receipt SHA256); 130 prior unchanged, +36 genuine successful backend job proofs on pinned main; no old job log sweep. Manifest SHA-256 `94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0`. Source SHA `dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1`; exact pinned supervised_feedback.py verified. 225 eligible forecasts, 223 label matches, 1 pending, 1 conflicting. All prior 166 first-published records unchanged, +57 exact events/labels corresponding to newly eligible legacy observed locks (53 bitwise p equal, 4 floating serialization differences ≤1.11e-16). All 223 have exact published pregame expanded snapshots joining sport/event/team/start IDs; provider lineage internal to historical feature computation remains uncertified. H2H min3 coverage zero (NBA 4 with any prior game, NHL 3, other leagues zero), no H2H weight.

Fixed direction comparisons on identical non-tied subset, not calibrated candidate forecasts, no fit or causal inference:

| Sport | Receipt match / raw accuracy/Brier/LL | Last5 vs Champion | Last10 vs Champion | Rest | Venue | Raw sport margin |
|---|---|---|---|---|---|---|
| NBA | 42; 29/42 / 0.2176 / 0.6250 | 24/30 vs 21/30 | 27/35 vs 24/35 | 22/37 vs 27/37 | 31/42 vs 29/42 | 29/42 vs 29/42 |
| NHL | 41; 24/41 / 0.2442 / 0.6811 | 14/33 vs 20/33 | 18/34 vs 21/34 | 16/30 vs 19/30 | 24/39 vs 23/39 | 22/41 vs 24/41 |
| NFL | 13; 7/13 / 0.2303 / 0.6410 | 6/9 vs 6/9 | 5/10 vs 6/10 | 6/9 vs 4/9 | 6/13 vs 7/13 | 9/13 vs 7/13 |
| NCAAF | 13; 9/13 / 0.2020 / 0.5921 | 5/11 vs 9/11 | 6/11 vs 7/11 | 3/13 vs 9/13 | unavailable | 7/13 vs 9/13 |
| NCAAB | 114; 88/114 / 0.1654 / 0.4936 | 59/85 vs 67/85 | 73/99 vs 77/99 | 55/111 vs 85/111 | 84/113 vs 87/113 | 82/114 vs 88/114 |

NBA recent and venue signal promising only as exploratory direction; recent/rest poor NHL, venue +1 only. NFL raw margin/rest small n; college football all measured signals worse except unavailable venue. NCAAB all raw directional metrics worse; no cross-sport weighting or pooled training. Feature-specific candidate Brier/LL and calibration unmeasurable without genuine probability model; baseline same-subset Brier/loss recorded in JSON.

Missing sport inputs (unavailable / zero model weight):
- NBA: possession-based pace, opponent-adjusted offense/defense, eFG, turnovers, rebounding, FT, lineups, injury/minutes.
- NHL: 5v5 xG, shots/quality, confirmed/projected goalie and GSAx, PP/PK, travel.
- NFL: EPA, success, QB/availability, pressure, turnovers, explosives, special teams, weather.
- NCAAF: adjusted efficiency, schedule/conference strength, QB/roster, bowl transfers/opt-outs, coaching/neutral venue.
- NCAAB: opponent-adjusted efficiency/four factors, tempo, opponent tier, roster/venue.

## Supervised feedback gates — no fit

As-of actual 07:08:18Z (02:08 ET), 24h final-label embargo, 200 eligible labels per sport/hash and ≥30 each class. Every sport blocked. No fitted coefficients, paired calibrated/raw metrics, or production eligibility.

| Sport | Matched | 24h embargo-eligible | Home/away labels | Further labels needed to count gate | Status |
|---|---:|---:|---:|---:|---|
| NBA | 42 | 36 | 23/13 | 164 (home ≥7, away ≥17) | No fit |
| NHL | 41 | 36 | 24/12 | 164 (home ≥6, away ≥18) | No fit |
| NFL | 13 | 13 | 7/6 | 187 (home ≥23, away ≥24) | No fit |
| NCAAF | 13 | 10 | 5/5 | 190 (home ≥25, away ≥25) | No fit |
| NCAAB | 114 | 71 | 60/11 | 129 (away ≥19) | No fit |

Archive quality: 25,416 observation-window and 313 publication-after-cutoff occurrences filtered. Missing cutoff 5,035 repeated occurrences across 66 distinct IDs (NCAAB unavailable/no-lock, not lock defects); missing home IDs 70,052 repeated occurrences across 422 stable event identifiers. These are repeated snapshot occurrences, not independent games. Require stable team IDs, timestamp-backed publication, external feature lineage and immutable prices; no gate relaxation.

## Separate replacement V4 observation — not original frozen

Actual successful backend run 52918215689 / job 163831792143 at 06:47:36Z. Dec28 replacement cache restored; TRACK_ONLY, production UNCHANGED, selected 0. Ledger rows 256 vs prior 199 and +57 graded Champion, but ZERO incremental matched V4 (same paired counts and metrics, rounding-level changes only). Exact paired event/odds data absent; source aggregate is observation, not independent row-level paired replay. Model sets include TORCH in four leagues, not original frozen.

| Sport | Paired games | Champion acc/Brier/LL | Replacement acc/Brier/LL |
|---|---:|---|---|
| NBA | 13 | 76.92% / 0.1853 / 0.5566 | 69.23% / 0.2010 / 0.5849 |
| NHL | 18 | 61.11% / 0.2377 / 0.6678 | 55.56% / 0.3051 / 0.8232 |
| NFL | 1 | 100% / 0.0088 / 0.0985 | 100% / 0.0862 / 0.3476 |
| NCAAF | 5 | 60.00% / 0.2282 / 0.6480 | 40.00% / 0.3091 / 0.8232 |
| NCAAB | 72 | 83.33% / 0.1232 / 0.3894 | 81.94% / 0.1091 / 0.3522 |

All review gates failed, no new paired outcomes, no CI. No official switch/promotion. Owner's separate NBA/NHL track-only trial routing belongs to coordinator; do not modify production or NFL/NCAA.

## Register evidence and handoff

- 06.01/06.02: independently executable frozen replay and scoped diagnostic baseline verified. 06.03/06.04: partial incremental diagnostics plus exact missed events and missing sport inputs. 06.05/06.06: Brier/log loss computed on eligible diagnostic cohorts. 06.07: calibration bins/ECE and pinned feedback gate audit; calibration fit blocked. 06.08: blocked by no verified historical market prices. 06.09: confidence bins computed; no new thresholds claimed. 06.10: complete local dated handoff, coordinator remote commit/readback required. Historical register labels not newly certified completion.
- Actionable ETA: after genuine timestamped per-sport features and stable IDs are accessible, 1–3 analyst hours for exact feature/label provenance audit and no-fit directional/ablation preparation; class/label gates data-cadence dependent, deficits above. Restore original frozen Challenger hash/source cutoff, exact common event/odds/risk and walk-forward provenance before official competition. Preserve history/no overwrites, no retraining or promotion.

## Additional independent receipt-frozen replay

Re-executed exact v1.6_raw component models against source feature rows inside each matched first-published public receipt (not legacy current snapshot). 223/223 matched probabilities at tolerance 1e−10; max absolute floating error 2.22e−16, zero exclusions/errors; NBA42, NHL41, NFL13, NCAAF13, NCAAB114. Unique exact expanded rows 223/223; no duplicate matched identity, no future receipt or source. This adds direct pregame publication proof for Champion research only, not original competition eligibility (training/source lineage and common frozen Challenger/price data absent). Executed:

```sh
python receipt_frozen_replay.py feedback_manifest_2026-12-31.json archive_cache ../inputs/models.zip 2026-12-31T07:08:18Z receipt_frozen_replay_result.json
```

Repeat with explicit generated-UTC ≤ publication guard reproduced all 223 identities, labels, metrics and tolerance confirmations; RF per-sport max floating error changed only at ~1e−16 (global max unchanged). No diagnostic outcome changed.
