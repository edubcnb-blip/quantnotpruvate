# Agent 06 — Champion v1.6_raw: independent operational diagnosis
**Status: diagnostic replay PASS; strict production-validation and model-promotion evidence FAIL (unavailable).** December 24, 2026 Eastern; frozen source main `1c9d986fff715e17eef1cff4d78d87ed61ed24cd`, backend run 51523642285, snapshot 01:08 ET.

## Actually executed, independently of the prior competition report
```bash
sha256sum competition/{models.zip,outcome_predictions.json,historical_results.json}
python competition/champion_replay.py competition/models.zip competition/outcome_predictions.json competition/historical_results.json > agent06/champion_replay_actual.json
python agent06/error_diagnostic.py agent06/champion_replay_actual.json competition/outcome_predictions.json > agent06/error_diagnostic_result.json
```
Exact registered input SHA-256 hashes match:
- Models: 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338
- Outcomes: 2ac69e1a926d39800bc349abde892164d292cbe6328a849e7c2d8899def75995
- Finals: 0787120c077e0134769214d0623856c728fc8ba832c01b286e891f5a53327116

534/534 original and 407/407 locked archived predictions reproduced at tolerance 1e-10 using frozen LR NBA and RF NFL/NHL/NCAAB/NCAAF heads; maximum discrepancy 3.33e-16. All 941 rows are records, not unique events. Prior run's numeric summaries reproduced; JSON is not byte-identical because of minute floating-point replay maximum rounding. No model fits, mutation, live deployment, paid requests, or wager simulation. Model source completion/training and point-in-time source feature lineage are uncertified. Finals are pinned repository ESPN scoreboard data, not independently fetched. Missing evidence is never reconstructed.

## What is actually being scored?
| Evidence | Correct / eligible | Accuracy | Interpretation |
|---|---:|---:|---|
| Published original, all decided | 349/495 | 70.51% | descriptive published grade |
| Published locked, all decided | 276/401 | 68.83% | descriptive published grade |
| Replay original strict identity/timestamp/final eligibility | 333/471 | 70.70% | diagnostic only |
| Replay T−4h to T−60m observed lock window with matching final | 182/274 | 66.42% | diagnostic only |
| Timely confirmed locks with certified competition evidence | 0 | N/A | no eligible promotion observations |

Locked diagnostic 7 UTC days, log loss 0.588336, Brier 0.203688, ECE 0.041917. 95% day-block accuracy interval 61.56–75.55%; LL .519689–.624462, Brier .173248–.219794. Too few independent days for promotion. Fixed untrained p=0.50 baseline comparison on same rows yields model-minus-coin log-loss 95% interval roughly −0.172 to −0.068, Brier −0.076 to −0.030; diagnostic only, not market odds. Always-home would get 173/274 (63.14%) vs Champion 182/274; richer baseline including no-vig price is absent. No claim of profitability.

### Same-event initial vs lock refresh — actual incremental learning signal
The 274 observed locked rows match 274 original rows with identical sport, event ID, start timestamp, and final result. On these same events, original was 180/274 (65.69%), locked 182/274 (66.42%). Delta +0.73 percentage points, 95% date-block interval −0.83 to +1.99 points; 6 improved and 4 worsened, illustrative exact two-sided McNemar p=.754. Lock refresh LL delta −0.00605 (95% interval −.00918 to +.000124), Brier delta −.00271 (95% −.00434 to +.00035). Comparison of refresh stages within the same model, NOT proof of improvement or on-time actual lock confirmation. Raw 70.70% vs 66.42% combines different events and is misleading as a change figure.

## Where the errors are
| Sport | Correct / n | Misses | Mean picked-side confidence | Accuracy | Confidence minus actual |
|---|---:|---:|---:|---:|---:|
| NBA | 17/35 | 18 | 62.81% | 48.57% | +14.24pp |
| NFL | 12/13 | 1 | 68.97% | 92.31% | −23.34pp |
| NHL | 16/34 | 18 | 57.05% | 47.06% | +10.00pp |
| NCAAB | 135/188 | 53 | 70.37% | 71.81% | −1.44pp |
| NCAAF | 2/4 | 2 | 60.70% | 50.00% | +10.70pp |

NCAAB is 188/274 (68.6%) of observations and 53/92 errors in raw count, but has positive diagnostic discrimination. NBA+NHL have 36/92 misses with only 69/274 observations and their log loss/Brier are worse than fixed p=.50 (NBA .707845/.257331, NHL .694032/.250389). NBA 2 of 2 stage-changed picks worsened, NHL 1 of 1 worsened, NCAAB 6 improved and 1 worsened. NFL 13 games and NCAAF 4 are insufficient for broad claims.

| Confidence in predicted winner | Correct / n | Accuracy | Mean confidence |
|---|---:|---:|---:|
| 50–59.99% | 50/91 | 54.95% | 54.84% |
| 60–69.99% | 49/82 | 59.76% | 64.91% |
| 70–79.99% | 35/49 | 71.43% | 74.38% |
| 80–89.99% | 31/35 | 88.57% | 84.89% |
| 90–100% | 17/17 | 100% | 92.79% |
74 of 92 misses arise in 50–69.99% confidence, but 47 of 52 high-confidence (≥80%) forecasts are NCAAB. This is a retrospective observation, NOT a threshold, lock adjustment or recommendation to bet. Without timestamp-matched two-sided decimal odds, no price/EV/ROI/drawdown or calibrated, deployable edge can be measured.

## Next diagnosis (no model change without separate authorization)
| Priority | Task | Test / acceptance | Work estimate |
|---|---|---|---|
| P0 | Record immutable point-in-time feature/event/price hashes and explicit actual confirmation time | Today's scheduler cannot claim a backdated lock; independently prove each observation precedes cutoff, team identity preserved and original unchanged | 1–3h engineering, one live cycle |
| P0 | Restore complete final-match/timestamp lineage | Retain all excluded rows with explicit reasons; per-event identity, timestamp, final source and status completeness; no retroactive fills | 1–2h |
| P1 | Diagnose 18 NBA & 18 NHL misses | Inspect rest, travel, injuries, NBA lineups, NHL goalie confirmation, sample size and opponent strengths as candidate hypotheses. Compare available snapshots before start; no future info. Stratify replay by feature evidence completeness, last refresh lag and home/away | 2–4h once data exists |
| P1 | Establish contemporaneous baseline | Keep fixed coin/always-home diagnostics, record pregame market no-vig two-sided odds only when legitimate source evidence already available; same-events day-block uncertainty and sport breakdown | 1–2h code, data-dependent |
| P2 | Prospective evaluation before any model changes | Predeclare per-sport 200 unique games/20 dates minimum and compare both frozen candidates on identical events/odds and policy; future holdout, no threshold optimization on these rows | ongoing data, not a promised calendar ETA |

Agent 06 independently produced the supplemental executable, inference output, diagnostic output and report in `agent06/`. No training or release. Strict score remains null; Champion remains the live master, with validation gaps explicitly surfaced.
