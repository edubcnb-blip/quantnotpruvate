# Agent 06 — frozen Champion offline replay
Run: 2026-12-24 Eastern, protocol v1.0 (pre-registered in commit a8d653515eb1ee1065e2fb5bff3f8c947cf25316). Status: DIAGNOSTIC REPLAY PASSED / COMPETITION INELIGIBLE.

## Immutable source identity

- Main revision at freeze: 1c9d986fff715e17eef1cff4d78d87ed61ed24cd.
- Model v1.6_raw, models.zip Git blob 3e2fc6142bf899b62d6f4d11f18c544c2d825815; SHA-256 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338, exactly matches published hash.
- public/outcome_predictions.json Git blob 6018d625bd2d8914ba2b7f90b5ce63bc86128c85, SHA-256 2ac69e1a926d39800bc349abde892164d292cbe6328a849e7c2d8899def75995; generated 2026-12-24T06:08:24.421451Z. Actual bytes verified.
- public/historical_results.json Git blob 1ac68de66e0653d2c39ff526be605e278daee563, SHA-256 0787120c077e0134769214d0623856c728fc8ba832c01b286e891f5a53327116; 555 repository ESPN final scoreboard game records. Exact identity/schedule/scores checked against original outcome ledger's final-identity flag, not independent external score retrieval.
- Original model source latest 2026-12-01 03:00 UTC; archive audit explicitly says exact original training source and completion timestamps uncertified. Archive's historical walk_forward.csv contains prior fold fits; not proof of a frozen model holdout. No retraining, feature reconstruction from future results or odds substitution.

## Executed
Loaded the five intended frozen model heads (NBA LR; NFL, NHL, NCAAB, NCAAF RF), verified feature and class contracts, and re-ran predict_proba from the actual recorded, timestamped feature values (not final scores). All 534/534 original and 407/407 locked rows reproduced at tolerance 1e-10; maximum difference 2.22e-16 in both. No duplicate identity rows in either ledger or historical finals. See champion_replay.py and champion_diagnostic.json. The replay confirms archived inference consistency, not actual point-in-time feature source provenance.

### Diagnostic results, separately reported, not paired or promotion-certified

| Archive cohort | Games | UTC days | Accuracy | Log loss | Brier | ECE, 10 bins |
|---|---:|---:|---:|---:|---:|---:|
| Original forecasts (all pregame; matched finals) | 471 | 9 | 70.70% | 0.557438 | 0.190268 | 0.056108 |
| Confirmed-ledger picks observed inside current T−4h to T−60m window, matched finals | 274 | 7 | 66.42% | 0.588336 | 0.203688 | 0.041917 |

Neither cohort has certified prospective features and original training lineage; the locked capture diagnostic does NOT assert actual on-time archive confirmation. Zero of the 274 eligible-observation rows has evidence of on-time lock confirmation. Exact final match uses archived ESPN-derived result records and verified final orientation in original outcome ledger. Original cohort excludes 24 missing/unverifiable exact final matches and 39 nonbinary/ungraded rows. Locked diagnostic excludes 107 outside capture window/current cutoff policy, 20 missing/unverifiable exact final matches and 6 nonbinary/ungraded rows. No retrospective repair of timestamps or lock.

Locked diagnostic 95% day-block bootstrap intervals, 10,000 replicates seed 20261224: accuracy 61.56–75.55%; log loss 0.519689–0.624462; Brier 0.173248–0.219794. Only seven UTC dates; these are descriptive, fragile and not paired superiority intervals. The JSON has chronological daily blocks, per-sport intervals, and calibration bin counts; none forms a qualifying promotion block.

| Sport (locked diagnostic) | Games | UTC days | Accuracy | Log loss | Brier | ECE |
|---|---:|---:|---:|---:|---:|---:|
| NBA | 35 | 5 | 48.57% | .707845 | .257331 | .142353 |
| NFL | 13 | 3 | 92.31% | .464544 | .147631 | .266672 |
| NHL | 34 | 4 | 47.06% | .694032 | .250389 | .099961 |
| NCAAB | 188 | 7 | 71.81% | .555603 | .189104 | .047671 |
| NCAAF | 4 | 3 | 50.00% | .584989 | .204990 | .184359 |

NCAAB dominates the aggregate; NBA/NHL locked evidence is weak and samples small. NFL small sample is not a certified advantage. No sport reaches 200 games / 20 UTC days in this diagnostic. No comparable frozen challenger rows, no verified timestamped two-sided ML odds and no chronological immutable market settlement ledger. ROI, maximum drawdown, paired metrics, composite score and strict comparative evaluation are null. No new wagering, no private side-bet history, no changed model settings.
