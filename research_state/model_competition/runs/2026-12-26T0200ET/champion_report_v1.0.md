# Agent 06 — Frozen Champion v1.6_raw diagnostic (December 26, 2026 ET, v1.0)

**Assignment:** Independently execute the existing, frozen Champion on the archived feature rows. Diagnose NBA/NHL weaknesses, compare original and lock observations on identical events, preserve the current model, and hand the evidence to Agent 07 and coordinator Agent 08. **Outcome: numeric replay PASS; strict comparative competition BLOCKED, no score or promotion.**

## Exact source and commands actually executed

Pinned repository [main commit 4201a09ce25c32c02836da9009df74cc0c6949b2](https://github.com/edubcnb-blip/quantnotpruvate/commit/4201a09ce25c32c02836da9009df74cc0c6949b2), obtained during the Dec26 audit. Source outcome generated 2026-12-26 03:53:26 UTC (Dec25 22:53:26 ET); age approximately 3h11m at Dec26 02:04 ET. Git blob IDs for all connector downloads independently reproduced with `git hash-object`; archive SHA-256 is identical to registered Dec24 frozen archive. All three input file checks passed.

| Input | SHA-256 | Git blob |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| public/outcome_predictions.json | b8d3173fd4397a818dea132b860500d6be2b5ce220e9778e61b7727719266dfb | c64203f0e66807cf16cd721eae1c5d0648061475 |
| public/historical_results.json | e1a9f6d622efec9b1f54f4c131b014d404d29155ac68ff9491a0d462a52ec4b1 | ed511db2e4ccc18f4f2b1600cc78bb5e377b5fbe |

Model identity v1.6_raw, TRACK_ONLY, production_certified=false, calibrated=false; source_latest_utc 2026-12-01T03:00Z declared, training completeness and original point-in-time source lineage uncertified. Primary models NBA LR, NFL/NHL/NCAAB/NCAAF RF. Same prior replay and error diagnostic logic, only day-specific input digests updated; added a separate immutable snapshot comparison checker.

```bash
# Run location in audit scratch: dec26/agent06/
sha256sum inputs/*
git hash-object inputs/*
python -m py_compile champion_replay.py error_diagnostic.py snapshot_diagnostics.py
python champion_replay.py inputs/models.zip inputs/outcome_predictions.json inputs/historical_results.json > champion_replay_actual.json
python error_diagnostic.py champion_replay_actual.json inputs/outcome_predictions.json > error_diagnostic_result.json
python snapshot_diagnostics.py ../../competition/outcome_predictions.json inputs/outcome_predictions.json inputs/historical_results.json > snapshot_diagnostic_result.json
```

All three scripts compiled and executed (exit 0); 1,009 numerical probability reproductions: 591/591 originals + 418/418 archive locked rows, zero discrepancies above 1e-10, largest absolute error 2.22e-16. Unique within each table; these 1,009 records are *not* 1,009 unique games. 564 historical final records; no duplicate identity rows. No model fittings, provider calls, deployment or wagering. Scripts require trusted hash-pinned inputs (joblib pickle is opened only after digest verification) and numpy/pandas/scikit-learn/joblib. Reproduce with source main pinned SHA; previous comparison input is Dec24 main 1c9d986fff715e17eef1cff4d78d87ed61ed24cd outcome JSON (SHA-256 2ac69e1a926d39800bc349abde892164d292cbe6328a849e7c2d8899def75995). Output/script digests are in champion_metrics.json.

## Current forecast and lock integrity

108 snapshot rows, only 83 RESEARCH_FORECAST (NBA24, NFL12, NHL25, NCAAB15, NCAAF7); 25 NCAAB UNAVAILABLE/INSUFFICIENT_TEAM_HISTORY. Do not describe all 108 as predictions available.

Of 418 locked archival rows: 418 observations by the recorded cutoff, 417 by actual T−60, 413 current T−60 cutoffs and five legacy cutoffs. **0 timely actual confirmations** using prediction <= observation <= confirmation <= both recorded cutoff and actual T−60; 124 explicit late, 294 missing, 53 confirmed after game start. Zero publication_verified true. Observed locks can be diagnostic but not proof of timely immutable publication. No odds/price/quote/bookmaker/stake fields in either archive result table; no priced moneyline settlement, hence no ROI, max drawdown, market baseline or eligible comparative score.

## Observed archive diagnostic, not competition metrics

| Sport | Original unique eligible correct/n, accuracy | Observed T−4h..T−60 correct/n, accuracy | Locked log loss | Locked Brier | Locked ECE | Locked UTC days |
|---|---:|---:|---:|---:|---:|---:|
| NBA | 45/73, 61.64% | 18/37, 48.65% | .711391 | .258966 | .142619 | 7 |
| NFL | 15/18, 83.33% | 13/14, 92.86% | .440911 | .138204 | .256562 | 4 |
| NHL | 26/53, 49.06% | 16/34, 47.06% | .694032 | .250389 | .099961 | 4 |
| NCAAB | 247/327, 75.54% | 135/188, 71.81% | .555603 | .189104 | .047671 | 7 |
| NCAAF | 5/8, 62.50% | 2/4, 50.00% | .584989 | .204990 | .184359 | 3 |
| **All (descriptive only)** | **338/479, 70.56%** | **184/277, 66.43%** | **.588031** | **.203615** | **.042979** | **9** |

Original aggregate log loss .557074, Brier .190167, ECE .052448 over 11 game-day UTC days. Original excludes 99 non-binary-graded, 1 tied/mismatched score, 12 unmatched/unverified final identities; observed locks exclude 113 outside window/policy, 16 nonbinary, 12 unverified final identities. Accuracy day-block 95% interval original 66.49–76.39%, observed locks 61.51–76.02%; observed-lock LL interval .517458–.624870 and Brier .172730–.219838. 10,000 fixed-seed (20261224) day-block resamples. Descriptive pooled sample weighted strongly to NCAAB (188/277), not sport-balanced promotion. Published decided records differ: original 346/492=70.33%; archived locks 277/402=68.91%. Those are broader than eligibility-filtered diagnostics.

### Identical-game original vs observed lock

277 common events with matching final: initial 182/277 (65.70%), observed lock 184/277 (66.43%), +0.72pp; 6 improved, 4 worsened, day-block delta 95% interval −0.85 to +1.99pp (crosses zero). LL delta −.006102, interval −.009210 to −.000003; Brier delta −.002733, interval −.004351 to +.000307. These small descriptive deltas from one short overlapping archival cohort do not prove model improvement. It is one fixed model at two capture stages, not two competing models. NBA 20→18 correct and NHL 17→16; NCAAB 130→135. NFL 13→13, NCAAF 2→2.

### NBA/NHL diagnostic causes

- NBA observed-lock confidence averages 62.91% while realized accuracy 48.65% (gap +14.26pp); near-coin (<60% confidence) only 6/15; >=70% 5/7 (too few for a threshold). LL .7114 and Brier .259 exceed constant-p=.5 no-skill (.6931/.25); day-block confidence intervals for excess LL [-.0834,+.0979], Brier [-.0392,+.0469] cross zero. Home pick rate 56.76% versus actual home wins 43.24%; home-selection bias is a hypothesis, not proof.
- NHL average confidence 57.05%, accuracy 47.06%, gap +10.00pp; 10/23 near-coin and no picks >=70%; LL .6940, Brier .2504 effectively at no-skill point estimates. Excess LL CI [−.0681,+.0446], Brier [−.0330,+.0217], crosses zero. Home picks 38.24% vs home wins 55.88%. Four UTC days only.
- NBA/NHL 37 combined errors among only 71 games. No independently timestamped pregame rest/travel/lineups, goalie confirmation or injury observations in model rows; do not infer why specific games failed. Current archived features only win rates, average margins, differences and sample counts. Audit these omissions and refresh timing prospectively before considering changes; confidence strata do not authorize bet filters.
- Source current declared latest cutoff and 24h floor are checked; exact schedule/team-name/final score and verified original final flag required, stable team IDs where available. Frozen chronological cohorts and whole day-block uncertainty are evaluated, but not a genuine new full walk-forward validation: model source completion, feature availability, independent official final and contemporaneous both-side odds provenance missing. No fitting or threshold optimization on these holdout rows.

## Snapshot correction finding: Dec24→Dec26

Original records 534→591, 57 new all PENDING; locks 407→418, 11 new (6 correct, 3 incorrect, 2 pending), zero prior records removed or overlapping probabilities changed. Twelve previously decided original and eight previously decided lock records now pending. All 12 original grades carry FINAL_SCHEDULE_IDENTITY_UNVERIFIED; matching sport/event IDs have schedule shifts from 10min to 2h absolute. One shared NCAAB event additionally has swapped home/away orientation in the new final record. These are identity/provenance corrections, not evidence of model performance deteriorating. Strict exact timestamp check remains mandatory: no force grading or old archive overwrite. Preserve earlier record/grade and append documented final identity correction after independently confirming schedule/sides.

## Decision and actionable blockers

- Strict timely Champion observation count **0**; paired qualifying games **0**; no paid data or new model training used to fill gaps. Score log loss/Brier/ROI/accuracy/calibration/drawdown for actual competition all null, no normalized composite. Per-sport minimum 200 matched games and 20 UTC days, 90% paired coverage, 100 settled eligible research tickets/model and 2 qualifying blocks not reached.
- P0: reconcile rescheduled/side-swapped final lineage append-only with source stamps; preserve exact capture and no retroactive locks. 1–2 engineering hours after official identity records accessible, plus actual next-game validation. Role06 does not alter production.
- P0: immutable T−60 publication and trustworthy source/price timestamps; no synthetic quotes. 1–3h engineering plus prospective observation; elapsed time to enough qualified data unknown.
- P1: compare NBA and NHL pre-event rest, injuries, lineups/goalies/sample coverage only where actual capture-stamped evidence exists, with predeclared same-event cohorts; 2–4h after data exists.
- P1: true frozen common day-block replay only after Agent05 can access authentic Challenger artifact plus matched data; no substitute. Agent07 separately validates, Agent08 receives this versioned report. Retain Champion unchanged. Explicit owner approval remains mandatory before any future promotion.
