# Agent 06 — Dec 30, 2026, independent Champion frozen-model replay v1.0

Completed inside the 02:00–03:00 ET window. Independent role 06; no main/production/model/private-ledger mutations, no paid calls, no original Challenger training. Local append-only handoff for coordinator, remote commit/readback pending coordinator.

## Provenance and actual execution

Main PIN: `6a056096234fe68b71b5751d2357ac0a84aac8d4`. Source snapshot generated 2026-12-30T06:33:01.824077+00:00; declared model source-latest 2026-12-01T03:00:00+00:00 (not independently certified training lineage). Model SHA-256 `60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338`, Git blob `3e2fc6142bf899b62d6f4d11f18c544c2d825815`. Outcomes SHA `cc25bf643e61045f7f73e58000540ab86defe23cfce7984ffa859e16207e6d15` blob `33839862c34712b305293aa7d9353d6085405afc`. Finals SHA `3149303202b0a8fc1230e682f7b36e7bf6cfa0f4873c7225c90da20b3b842271` blob `04c5f66558380663792f2a152c7278442df797ff`. Expanded SHA `a063b6a752fa34d0f9e318fad360b589f97d4753d79e8241142ae0632b0e20c6` blob `f143b3f3cdaee64cf9acb0235aa31e8cf4d9f63c`. Public data only; final records from pinned repository not independently re-fetched from scoreboard. Reproduced 822/822 original and 584/584 locked probabilities (1406 total; max absolute error 2.22e-16). Model bytes unchanged; prior scripts reused with current input hash pins. 12/12 Champion regression tests, 9/9 pinned supervised self-tests, 6/6 new matchup tests passed (27 distinct checks).

Commands executed from role06 directory (archives/cache are local public research inputs):


```sh
python champion_replay.py ../inputs/models.zip ../inputs/outcome_predictions.json ../inputs/historical_results.json > champion_replay_actual.json
python error_diagnostic.py champion_replay_actual.json ../inputs/outcome_predictions.json > error_diagnostic_result.json
python snapshot_diagnostics.py ../../dec29/inputs/outcome_predictions.json ../inputs/outcome_predictions.json ../inputs/historical_results.json > snapshot_diagnostic_result.json
python incremental_diagnostic.py ../../dec29/agent06/champion_replay_actual.json champion_replay_actual.json ../../dec29/inputs/outcome_predictions.json ../inputs/outcome_predictions.json > incremental_diagnostic_result.json
python -m py_compile *.py
python test_champion_evidence.py
python supervised_feedback.py --self-test
python verify_feedback_archive.py feedback_manifest_2026-12-30.json archive_cache feedback_archive_validation.json
python supervised_feedback.py --manifest feedback_manifest_2026-12-30.json --cache archive_cache --inspect --output feedback_inspect.json
python supervised_feedback.py --manifest feedback_manifest_2026-12-30.json --cache archive_cache --as-of 2026-12-30T07:08:24Z --output feedback_result.json
python matchup_receipt_diagnostic.py feedback_manifest_2026-12-30.json archive_cache 2026-12-30T07:08:24Z matchup_receipt_diagnostic_result.json
python test_matchup_receipt_diagnostic.py
```

Initial stale-hash checks in the error/feedback-quality scripts failed closed; updated only explicit current input pins, then reran. Separate quality and cutoff-status scripts executed; no gate/model change.

## Historical diagnostic performance — strict competition not established

Original = archived initial prediction. Observed-lock = archived capture within eligible T-4h to T-1h window, not necessarily timely confirmed or independently published. Both exact final identity/schedule/score filters. Metrics are not strict OOS guarantees. Brier/log loss/ECE lower is better. Sample counts are distinct within cohort, not pooled across sports.

| Sport | Original correct/n | Acc | Brier | Log loss | ECE10 | Observed-lock correct/n | Acc | Brier | Log loss | ECE10 |

|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|

| NBA | 68/107 | 63.55% | 0.2311 | 0.6527 | 0.0785 | 41/71 | 57.75% | 0.2400 | 0.6714 | 0.1263 |

| NHL | 46/89 | 51.69% | 0.2551 | 0.7043 | 0.1325 | 36/70 | 51.43% | 0.2474 | 0.6878 | 0.1141 |

| NFL | 22/31 | 70.97% | 0.1969 | 0.5735 | 0.1353 | 20/27 | 74.07% | 0.1825 | 0.5372 | 0.1777 |

| NCAAF | 10/18 | 55.56% | 0.2228 | 0.6327 | 0.0773 | 8/14 | 57.14% | 0.2239 | 0.6348 | 0.1186 |

| NCAAB | 308/400 | 77.00% | 0.1610 | 0.4875 | 0.0714 | 195/260 | 75.00% | 0.1709 | 0.5097 | 0.0540 |

| Overall | 454/645 | 70.39% | 0.1891 | 0.5530 | 0.0598 | 300/442 | 67.87% | 0.1965 | 0.5695 | 0.0611 |

Original dates Dec 16–30 (15 UTC days); observed-lock Dec 18–30 (13 UTC days). Day-block accuracy 95% interval original 66.40–74.77%, observed 62.19–74.21%. Added 82 original outcomes, 61 correct; 81 observed outcomes, 62 correct; no removed or prior p/y changes. Observed new: NBA 7/9, NHL 7/11, NCAAB 46/58, NCAAF 2/3, NFL 0; exact same frozen model. This is a changing cohort, not demonstrated model improvement.

Same 442 observed events original 297/442 vs lock 300/442 (+0.68pp, 95% day-block interval −1.10 to +2.42pp); log-loss delta −0.00538, Brier delta −0.00252. NBA original 43→41/71; NHL 37→36/70. NBA mean confidence 61.57% against 57.75% accuracy; <60% 20/36 and >=70% 10/12. NHL mean confidence 56.61% against 51.43%; <60% 26/52, >=70% none; 33 home picks vs 43 home winners in 70. Both sports coin-reference interval crosses 50%; no proven advantage.

Raw lock counts 584: 584 before recorded cutoff, 583 before actual T−60, 579 current T−60 policy; 25 ordered timely confirmations (24 graded eligible), 265 late, 294 no confirmation; 58 confirmations after start (subset). Original excludes 25 identity/absent, 1 tie/score mismatch, 151 ungraded; observed excludes 113 window/policy, 21 identity/absent, 8 ungraded. Zero independent publication verification in legacy lock feed, strict original protocol count 0. No contemporaneous odds fields; ROI/drawdown unavailable. No certified feature timestamp/training provenance, actual original Challenger inaccessible, no valid common competition score. Current slate 161 rows/146 forecasts, 15 unavailable NCAAB; not a model change.

## Separate fresh receipt-matched five-sport research (no fitted model)

130 independently hash-verified receipt/gzip pairs (260 Git blobs), 94 prior records and 36 new successful backend job logs, no duplicate historical sweep. Exact timestamped proof lines and blob SHA in manifest; SHA 477b89c31f61fd2ff0ffb6b7fb97a15432a9bdf9db97cce1e8daa5e0ea9bb6f3. Pinned script SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1. 168 eligible first-published forecasts, 166 matching labels (+80 vs previous 86), one final pending, one conflicting. All 166 join fresh pregame expanded snapshots with exact sport/event/team/start IDs and source-observed ≤ capture ≤ publication ≤ pregame cutoff; internal provider lineage remains unverified. H2H only exact earlier matching IDs from the same archived receipt, shrink n/(n+5), minimum 3. None qualify; NBA 2 and NHL 3 games have one prior, other sports 0. No arbitrary weight. Every sport separate directional comparison (non-tied identical games, not new probability predictions or multi-feature ablation).

| Sport | Receipt matched | Last5 direction vs Champion | Last10 | Rest | Venue | Raw sport margin |

|---|---:|---|---|---|---|---|

| NBA | 36 | 22/26 vs 17/26 | 24/31 vs 21/31 | 18/32 vs 23/32 | 26/36 vs 24/36 | 25/36 vs 24/36 |

| NHL | 36 | 12/29 vs 16/29 | 15/29 vs 17/29 | 14/26 vs 16/26 | 20/34 vs 19/34 | 18/36 vs 20/36 |

| NFL | 13 | 6/9 vs 6/9 | 5/10 vs 6/10 | 6/9 vs 4/9 | 6/13 vs 7/13 | 9/13 vs 7/13 |

| NCAAF | 10 | 2/8 vs 6/8 | 3/8 vs 4/8 | 1/10 vs 6/10 | unavailable | 5/10 vs 6/10 |

| NCAAB | 71 | 45/53 vs 45/53 | 51/64 vs 53/64 | 36/68 vs 56/68 | 60/70 vs 58/70 | 57/71 vs 59/71 |

NBA small-sample last5/last10 direction looks promising; NHL recent form and raw goal margin are worse. Venue direction appears mildly helpful both. NFL raw margin/rest potentially useful but n=9–13; college football raw metrics poor and venue unavailable; NCAAB venue small improvement, rest worse. These are exploratory direction counts; no feature probabilities, incremental fit, statistical superiority, Brier/log-loss improvement, confidence thresholds, or promotion can be asserted. Exact per-sport comparison baseline Brier/loss in JSON. Missing sport-specific data:

- NBA: pace, opponent-adjusted efficiency, effective field goal rate, turnover rate, offensive rebounding rate, free-throw rate, lineup/minutes/injury availability, travel/back-to-back detail

- NHL: five-on-five xG, shot quality/volume, starting goalie, GSAx/save quality, PP/PK, travel

- NFL: EPA/play, success rate, QB efficiency/availability, pressure/sacks, turnovers, explosive plays, special teams, weather

- NCAAF: opponent-adjusted efficiency/EPA, success/explosiveness, schedule/conference strength, QB/roster availability, bowl opt-outs/transfers, coaching context

- NCAAB: opponent-adjusted efficiency, effective field goal rate, turnover rate, offensive rebounding rate, free throw rate, tempo, opponent tier, roster availability

## Supervised feedback gates — no fit

As-of 2026-12-30T07:08:24Z; 24h final-label embargo; minimum 200 per sport/model hash and each class ≥30. No fit/coefficient, no OOS paired scores.

| Sport | Matched | Eligible training after embargo | Home/away class counts | Status |

|---|---:|---:|---:|---|

| NBA | 36 | 27 | 16/11 | No fit |

| NCAAB | 71 | 14 | 14/0 | No fit |

| NCAAF | 10 | 7 | 3/4 | No fit |

| NFL | 13 | 13 | 7/6 | No fit |

| NHL | 36 | 25 | 18/7 | No fit |

Archive quality: 19,350 forecast observation-window and 219 publication-after-cutoff occurrences filtered. Missing cutoff exceptions 4,501 occurrences across 59 distinct IDs (unavailable/no-lock NCAAB, not lock defects); missing home IDs 54,860 occurrences across 422 distinct event IDs. Repeated snapshot occurrences are not games. Repair stable team IDs/label history, timestamped publication and feature lineage; keep gates.

## Independent observation of latest replacement V4 aggregate (not original frozen)

Backend run 52695243822, job 163081374953, decoded log 2026-12-30T06:33:20.198374+00:00, TRACK_ONLY, production unchanged, production_selected=0, ledger_rows=199 (public shadow aggregate only). Contains TORCH in four league model sets; do not mix with original frozen. No matched row-level odds/event/identity artifact here, no independent replay of aggregate or strict certification.

| Sport | paired | Champion acc/Brier/LL | New replacement acc/Brier/LL |

|---|---:|---|---|

| NBA | 13 | 76.92% / 0.1853 / 0.5566 | 69.23% / 0.2010 / 0.5849 |

| NCAAB | 72 | 83.33% / 0.1232 / 0.3894 | 81.94% / 0.1091 / 0.3522 |

| NFL | 1 | 100.00% / 0.0088 / 0.0985 | 100.00% / 0.0862 / 0.3476 |

| NCAAF | 5 | 60.00% / 0.2282 / 0.6480 | 40.00% / 0.3091 / 0.8232 |

| NHL | 18 | 61.11% / 0.2377 / 0.6678 | 55.56% / 0.3051 / 0.8232 |

NBA and NHL both trail on all three metrics, no CI (2–3 days), all league review gates fail. Source aggregate not independent proof of full matched inputs. No switch recommended; observe authorized NBA/NHL trial only, NFL/NCAA unchanged. Actual selection/trial routing is coordinator responsibility.

## Register evidence and actionable next steps

- 06.01 and 06.02: scoped replay/baseline independently executed, verified by local data, not all original protocol conditions. 06.03 and 06.04: partial diagnostic; sport-specific inputs and sample/price provenance missing. 06.05, 06.06: scoped Brier/log loss computed. 06.07: calibration bins/ECE available; independent supervised fit blocked. 06.08: blocked no immutable contemporary prices. 06.09: confidence-range metrics computed. 06.10: this daily local handoff complete, remote commit/readback pending coordinator.

- Next ~1–3 analyst hours after obtaining authenticated timestamped historical per-sport feature archives: exact team-ID repair, source/feature cutoff audits, separate no-fit comparisons and preregistered ablation. Accumulate 200/30 verified label gates and ≥24h embargo per sport; actual ETA data cadence dependent. Need original model hash/source cutoff and genuine matched timestamped odds/rows before official paired competition. No fallback weights or pooling. See JSON evidence hashes and executable sources. No model mutation/fit or deployment occurred.
