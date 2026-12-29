# Agent 06 | Frozen Champion v1.6_raw | 2026-12-29 morning | v1.0

**Assignment:** independently reproduce the frozen incumbent on changed public inputs; diagnose original vs eligible locks, NBA/NHL underperformance and actual data gaps; separately execute the authorized supervised-feedback research. **Outcome:** 1,296/1,296 numerical predictions reproduced; 563 original and 361 observed-lock diagnostic grades. Zero strict published competition locks, no qualifying frozen Challenger pairs, no official competition score, no model changes or promotion.

## Exact inputs and execution

Current main pin [069442578430005ecb1ce9c42d31e915e4a08c1b](https://github.com/edubcnb-blip/quantnotpruvate/commit/069442578430005ecb1ce9c42d31e915e4a08c1b). Archive generated 06:32:28.983421Z (01:32 ET), declared source latest 2026-12-01T03:00Z; frozen version v1.6_raw, TRACK_ONLY. I independently recomputed all SHA-256 and Git blob IDs; connected GitHub source text and pinned main tree independently established expected blob identities (binary line read unsupported; tree verified). Also established previous immutable report replay, previous manifest and exact feedback source blob identities (six checked, see remote_blob_proof.json). No prior archive was overwritten. Model byte hash unchanged; outcome/finals changed.

| Input | SHA-256 | Git blob |
|---|---|---|
| models.zip | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 |
| public/outcome_predictions.json | e130b48f5b0ea60dfd2fb49c64dd9a6967a08d6c152dc2ec42efac18df5561b7 | 8b29b980bb1e9ed62b0a1354946361e3487c6fdf |
| public/historical_results.json | 03451cf79e522a8a668e802dd8ca87ad5d19db96fa3a01a345b35f01686b0bf0 | 42e855dd9acabb0471b7d63b3b72d7cc7a5599c5 |

Actual commands from scratch workspace (local audit only):

```bash
python dec29/agent06/champion_replay.py dec29/inputs/models.zip dec29/inputs/outcome_predictions.json dec29/inputs/historical_results.json > dec29/agent06/champion_replay_actual.json
python dec29/agent06/error_diagnostic.py dec29/agent06/champion_replay_actual.json dec29/inputs/outcome_predictions.json > dec29/agent06/error_diagnostic_result.json
python dec29/agent06/incremental_diagnostic.py dec28/agent06/champion_replay_actual.json dec29/agent06/champion_replay_actual.json dec28/inputs/outcome_predictions.json dec29/inputs/outcome_predictions.json > dec29/agent06/incremental_diagnostic_result.json
python dec29/agent06/snapshot_diagnostics.py dec28/inputs/outcome_predictions.json dec29/inputs/outcome_predictions.json dec29/inputs/historical_results.json > dec29/agent06/snapshot_diagnostic_result.json
python -m py_compile dec29/agent06/{champion_replay,error_diagnostic,incremental_diagnostic,snapshot_diagnostics,feedback_quality_diagnostic,verify_feedback_archive,test_champion_evidence}.py
python dec29/agent06/test_champion_evidence.py
```

Actual 795/795 original + 501/501 observed locks = 1,296/1,296 records reproduced from five exact frozen model bundles and archived feature vectors. Max absolute difference 2.22e−16, zero mismatch, all 12/12 Champion regression assertions passed; 7 scripts compiled in that command, additional cutoff classifier compiled separately. Replay output SHA-256 42570b53d424b17ae76538ff2c1ad0c2b393a5dda7bd40e70418226975239e80; yesterday's replay blob 3e02690115c78b52a44846f0d7ac4b045612b249. Local diagnostics only updated hash pins and test expected cohorts for today's authorized audit. Initial post-run display script used wrong output key, not a replay failure; reran with correct key. Artifact deserialization limited to trusted pinned model archive. Source cutoff plus 24h embargo verified in replay, but full training and point-in-time feature lineage not independently established; final archive = pinned ESPN scoreboard records, not independently re-fetched official source.

## Changed snapshot and eligibility

Current 202 RESEARCH_FORECAST out of 234 rows (NBA24, NHL24, NFL1, NCAAB143, NCAAF10); 32 NCAAB unavailable insufficient history. Original archive 795 (+65 pending); 28 existing originals pending→settled (23 correct,5 wrong). Raw observed locks 501 (+29: 23 correct,5 wrong,1 pending). 673 final rows. No duplicate event keys, removed raw records, probability revisions, or previously decided→pending regressions.

501/501 observed before recorded cutoff, 500 actual T−60 before start, 496 current T−60 policy. Five ordered timely confirmations (unchanged), 202 late (+29), 294 missing (unchanged), 58 after game start. **Zero publication_verified across 501; zero strict competition locks.** No archived odds/price/quote/bookmaker/stake fields. No ROI or drawdown proxy. Original exclusions 207 nonbinary/pending, 24 final identity unverified/absent, 1 score mismatch/tie. Observed lock exclusions 113 capture outside policy, 20 unverified final, 7 ungraded. Same event/start and sides/scores exact against pinned finals. Diagnostic policy T−4h to T−60 observation is NOT proof of durable publication or strict walk-forward validation.

## Diagnostic metrics (not official paired model competition)

| Sport | Original n/correct | Accuracy | Brier | Log loss | ECE10 | Observed lock n/correct | Accuracy | Brier | Log loss | ECE10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 563/393 | 69.80% | .192748 | .562098 | .049705 | 361/238 | 65.93% | .203822 | .587207 | .069890 |
| NBA | 98/61 | 62.24% | .235063 | .660886 | .087698 | 62/34 | 54.84% | .247679 | .687477 | .133086 |
| NFL | 31/22 | 70.97% | .196950 | .573549 | .135326 | 27/20 | 74.07% | .182547 | .537237 | .177718 |
| NHL | 78/40 | 51.28% | .255995 | .706330 | .134851 | 59/29 | 49.15% | .248325 | .689723 | .128063 |
| NCAAB | 341/261 | 76.54% | .164695 | .497174 | .066196 | 202/149 | 73.76% | .178990 | .530406 | .048247 |
| NCAAF | 15/9 | 60.00% | .216447 | .618954 | .094731 | 11/6 | 54.55% | .226149 | .637901 | .170592 |

ECE10 descriptive probability calibration, NOT a fit. Day-block bootstrap (10,000 resamples, fixed seed) 95% CI original accuracy [65.58,74.95]%, Brier [.17206,.20890], loss [.51383,.59943]; observed-lock accuracy [60.84,72.94]%, Brier [.17563,.22292], loss [.52159,.63121]. Original 14, locked 12 UTC game days; overlapping events. No paired Challenger score.

**Only incremental eligible rows:** +28 in each cohort, same new events, all prior p/y unchanged. 23/28 correct (82.14%) in both; by sport NBA3/4, NFL1/1, NHL4/7, NCAAB14/14, NCAAF1/2. Incremental original Brier .121669/loss .387198; lock .123973/.391949. Cumulative original 69.16→69.80%, lock 64.56→65.93% due to newly added results, notably 14/14 basketball; not changed model or statistically demonstrated improvement.

**Same-game lock comparison:** 361 exact common events within Champion, first 237/361→lock 238/361, +0.277 percentage points (9 improved,8 worsened), day-block 95% CI [−1.81,+2.27] pp, illustrative McNemar p=1.0. Brier delta −.002785, loss −.006138, day-block intervals [−.004426,−.000327] and [−.009370,−.001147]; descriptive lower errors, not comparison of competing variants. NBA36→34/62; NHL31→29/59; NCAAB144→149/202; NFL20→20/27; NCAAF6→6/11. Difference between unpaired cohorts partly selection effect.

### NBA/NHL causes: documented diagnostic hypotheses, not causal certainty

NBA mean confidence 61.54% vs 54.84% accuracy (6.70pp overconfidence); near coin <60% 17/31 correct; ≥70% 9/11 correct, small sample. Same-event loss in wins −2, same-event accuracy CI crosses zero; fixed coin loss/Brier comparison CI also crosses zero. Check actual publication timings and immutable features/availability before any claim of improvement. NHL 29/59 (49.15%) vs mean confidence 56.63% (7.48pp overconfidence), home picks 27/59 (45.76%) vs home wins 37/59 (62.71%), near coin 20/44 correct and none ≥70%. Same event −2 wins, Brier increases .000497 and loss .001033; uncertainty intervals cross zero. These support investigating feature availability and home-away orientation, not adjusting frozen probabilities. No evidence confirms reliable new feature lineage or verified historical prices; no risk/threshold recommendations.

Observed-lock confidence bins (n, correct): .50–.60=136/75, .60–.70=101/59, .70–.80=57/41, .80–.90=43/39, .90–1=24/24. Small subgroup counts, retrospective diagnostics only.

## Separate supervised feedback — executed, no fit

Pinned [source 94487d…](https://github.com/edubcnb-blip/quantnotpruvate/blob/94487d111ffb29bc92a7fb823f96496359ded866/research/supervised_feedback.py) SHA-256 dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1 Git blob 559d1ac9aa63de49d005c804f8247ae9b78f1a33. Previous verified 60-pair manifest from [Dec28 immutable report](https://github.com/edubcnb-blip/quantnotpruvate/blob/f7cce8b49c9db2222e3a5716df2b4596f127cf93/research_state/model_competition/runs/2026-12-28T0200ET/feedback_manifest_2026-12-28.json) SHA-256 661314015a0564f5d9aeabac621a1b8eace12a8e7bdba864d542a09e1ea774b8, Git blob 5f792cbc4f7ea249e100fa8b4029f1d9f76012e1. Previous 60 unchanged; 34 new successful backend runs found via public GitHub REST workflow runs status=success since 2026-12-28T06:47:36Z. All 34 actual successful omniquant job statuses read via GitHub connector and all 34 actual timestamped log markers retrieved via decoded-log connector, not guessed from commit timestamp. No repeated old log sweep. Pinned main tree provided 68 new blobs; each fetched at the log's exact immutable commit, bytes independently verified against Git blob and receipt snapshot SHA-256/time/scope/mode.

**94/94 receipt/gzip pairs verified; 188 blobs**, 0 invalid entries. Latest exact marker and metadata:

```text
job 162302630745
2026-12-29T06:32:55.1910852Z VERIFIED_DURABLE_RESEARCH_RECEIPT 069442578430005ecb1ce9c42d31e915e4a08c1b research_state/backend_runs/2026-12-29/52464964981.1.json
receipt blob eec85509b8f64590d699fb093599f2685c52bf65
snapshot blob 96627d97570fffcdf1448ad2551e6778c07719f5
```

Actual commands:

```bash
python dec29/agent06/supervised_feedback.py --self-test
python dec29/agent06/verify_feedback_archive.py dec29/agent06/feedback_manifest_2026-12-29.json dec29/agent06/archive_cache dec29/agent06/feedback_archive_validation.json
python dec29/agent06/supervised_feedback.py --manifest dec29/agent06/feedback_manifest_2026-12-29.json --cache dec29/agent06/archive_cache --inspect --output dec29/agent06/feedback_inspect.json
python dec29/agent06/supervised_feedback.py --manifest dec29/agent06/feedback_manifest_2026-12-29.json --cache dec29/agent06/archive_cache --as-of 2026-12-29T07:07:24Z --output dec29/agent06/feedback_result.json
python dec29/agent06/feedback_quality_diagnostic.py dec29/agent06/feedback_manifest_2026-12-29.json dec29/agent06/archive_cache dec29/agent06/feedback_quality_diagnostic_result.json
python dec29/agent06/feedback_cutoff_status.py dec29/agent06/feedback_manifest_2026-12-29.json dec29/agent06/archive_cache dec29/agent06/feedback_cutoff_status_check.json
cmp dec29/agent06/feedback_cutoff_status.json dec29/agent06/feedback_cutoff_status_check.json
```

9/9 self-tests passed, cutoff classifier output byte-identical on rerun. Actual as-of 02:07:24 ET; manifest SHA 31e2a1244b8afb8ee8202fa69185b89548311b256b29650c98b7285e020a64f1; feedback result SHA af134aef1fafadaf34630a449d937c90bd519fba139440912bade313b9360d72; inspect SHA 1758316d0d2e642efa28450c316660ab7b831e1fd4dc29c4774e3eecbeab0563. No production changes; pinned source unchanged, no fitting unless gates. Agent07 notified with exact inputs and as-of for independent rerun.

| Sport | Matched unique labels | 24h embargo-ready labels (home wins/losses) | Remaining to min200, also min30 each class |
|---|---:|---:|---:|
| NBA | 27 | 23 (13/10) | 177 |
| NFL | 13 | 12 (6/6) | 188 |
| NHL | 25 | 18 (14/4) | 182 |
| NCAAB | 14 | 0 | 200 |
| NCAAF | 7 | 5 (2/3) | 195 |
| Total | 86 | 58 (not pooled) | sport-specific gates |

Previous 58 labels→86 (+28); **NCAAB first 14 matched, zero past 24h embargo**. All sports below 200 minimum and 30 each class, no coefficients, no scored OOS pairs, paired raw/calibrated accuracy/Brier/log loss all null, fit not allowed. 86 verified publication/label research matches, **not** 86 strict frozen-competition confirmed locks. Publication receipts prove research snapshot availability, not historical feature provenance or odds.

### Corrected data quality diagnosis

All 94 outcome/history sources FRESH. 13,212 rejected occurrences (13,102 outside T−4h forecast prediction/observation window, 110 publication after cutoff); 3,560 missing cutoff exception occurrences, 57 distinct implicated event IDs. Prior 51→57. However **all** missing-cutoff rows were nonforecast NCAAB: 3,520 UNAVAILABLE insufficient history (57 IDs) and 40 NO_LOCK (25 overlapping IDs), **zero RESEARCH_FORECAST missing cutoff**. Do not call these 57 actual lock defects; correction independently agrees with coordinator classification. Some unavailable records appropriately have no cutoff. Prior oversized defect characterization corrected; retain gate and improve schema/status distinction in a separate approved task if needed.

Historical missing home_id 39,668 repeated occurrences, 422 distinct IDs (unchanged): 302 NCAAB,52 NBA,43 NHL,16 NFL,9 NCAAF. These counts overlap snapshots and do not mean 39,668 unique defects. New matched NCAAB labels prove some fresh identity coverage exists, but do not certify a repair of historical identities or a new model. No inferred missing IDs, fabricated timestamps, retroactive locks or lowered gates.

## Task evidence & direct handoff to Agent08

- **06.01,06.02:** PASS scoped: exact frozen replay, 1296 matches, observed and original historical diagnostic baseline reproducible; not strict validation.
- **06.03,06.04:** PARTIAL sport diagnosis: NBA/NHL same-event, overconfidence, low-confidence and home-side imbalance measured; prospective feature lineage/cause still unknown. Estimated data engineering review 1–3h after authorized qualified feature snapshots, no ETA for required prospective sample.
- **06.05,06.06:** PASS scoped: Brier/log loss calculated from exact eligible diagnostic captures; not official paired model scores.
- **06.07:** PARTIAL: measured ECE and feedback quality; 86 matches, no fit under sample/class/embargo gates, independent calibrated OOS evidence unavailable. Need 200/sport/model, 30 each class, then OOS >=100. ETA data-dependent, no training workaround.
- **06.08:** BLOCKED: no historical contemporaneous matched quotes, settlement/pricing or risk assumptions. Archive price lineage, identical event/time/quote evidence required. No wager or ROI claim.
- **06.09:** PASS scoped: confidence strata counts and paired same-model timing uncertainty; not deployable thresholds or causation.
- **06.10:** LOCAL COMPLETE; evidence sent to role07 and coordinator; remote publication requires coordinator verified receipt. Never claim published before remote readback.

**Keep frozen Champion; no promotion recommendation.** Strict paired cohort count zero, all six weighted metrics null. Highest-priority operational follow-up is actual lock publication, not fabricate confirmation; stable team identity history as allowed and prospective windows (1–3h estimated engineering diagnosis; user approval needed for production changes). No private data, wager execution, paid API, dispatch, deployment, training or original source changes in this role.
