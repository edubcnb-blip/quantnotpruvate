# Agent 08 handoff — independent OmniQuant model competition, December 29, 2026 ET

**Decision: KEEP CHAMPION v1.6_raw / NO PROMOTION.** Roles 05–07 were independently executed in the authorized 02:00–03:00 ET window. Public research only. No original-model training, deployment, main/register/ledger writes, wagers or paid calls. Publish only append-only dated reports to model-competition-reports. Agent08 receives this handoff for later acceptance, not a claim it accepted it.

Source main [069442578430005ecb1ce9c42d31e915e4a08c1b](https://github.com/edubcnb-blip/quantnotpruvate/commit/069442578430005ecb1ce9c42d31e915e4a08c1b), previous reports f7cce8b49c9db2222e3a5716df2b4596f127cf93. Source export 01:32:28 ET, 202 available Champion TRACK_ONLY forecasts of 234 rows (NCAAB143, NBA24, NHL24, NCAAF10, NFL1; 32 unavailable NCAAB due insufficient history). Original v1.6_raw archive unchanged. Model source latest 2026-12-01T03:00Z reported, training lineage not certified. Not live certification.

## 05: Original Challenger blocked, separate new shadow comparison evidence

Actual original frozen artifact, digest, source cutoff, matched time/odds and archived lineage remain unrecovered; cache byte access not provided by read-only metadata. New exact-prefix inventory only retains Dec28 cache 12849107581 and audit 12849075850. No new original bundle/artifact/release; no duplicate historical sweep. Dec28 scheduled run [52312534408](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52312534408) deferred at 14:12Z, verify/train skipped. Dec28 training run explicitly executed with Torch, so its newly dated cache must not stand in for the original frozen model.

**New evidence:** latest [backend 52464964981](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52464964981) job 162302630745 restored both Dec28 cache keys at 06:31:46–47Z. Actual log at 06:32:48.6970198Z `V4_SHADOW`: 117 ledger rows, 28 logged paired outcomes, production UNCHANGED/selected 0. Earlier Dec29 logs 26→27→28 cumulative pairs are not pooled. The fresh model sets include TORCH for NBA/NCAAB/NFL/NHL and a separate NCAAF ensemble from the new cache. None eligible for review; no genuine frozen artifact/source/cutoff or strict comparable cohort. This observation is separate from official competition and not independently certified backtest performance.

| Sport | Logged pairs | Champion accuracy | Newly trained V4 accuracy | Champion Brier / LL | Fresh V4 Brier / LL |
|---|---:|---:|---:|---:|---:|
| NBA | 4 | 75% | 75% | .181705/.547040 | .194022/.578351 |
| NHL | 7 | 57.14% | 57.14% | .230358/.652909 | .286259/.779256 |
| NFL | 1 | 100% | 100% | .008807/.098546 | .086204/.347581 |
| NCAAB | 14 | 100% | 100% | .043166/.192054 | .024395/.141293 |
| NCAAF | 2 | 50% | 50% | .247153/.685135 | .255248/.703738 |
| Sample-weighted log diagnostic | 28 | 82.14% | 82.14% | .123098/.389861 | .132791/.410763 |

Aggregate derived from one latest log's per-sport means; no cross-run duplication, no claim of raw independently reproduced row-level data or statistical superiority. All sport sample sizes 1–14, 1–2 UTC days, CIs unavailable, no ROI/drawdown or verified price/settlement. All 28 excluded from original frozen score. No new training by this task. Actual log excerpts, exact job ID and receipt in current_receipt_evidence.json; Role07 separately verified.

## 06: Frozen Champion actual replay

1296/1296 numerical archived probability records reproduced (795 originals +501 locks, not unique games), max absolute error 2.22e-16, 12 regression tests. Changed exact inputs only. 28 new eligible diagnostic examples per cohort, same 28 games, 23 correct; no common probability or label changes, no removals. Original archive diagnostic 393/563 (69.80%, 14 UTC days), Brier .192748, LL .562098, ECE .049705. Observed-lock 238/361 (65.93%, 12 UTC days), Brier .203822, LL .587207, ECE .069890.

| Sport | Original stage diagnostic | Observed-lock diagnostic | Brier lock | LL lock |
|---|---:|---:|---:|---:|
| NBA | 61/98 (62.24%) | 34/62 (54.84%) | .247679 | .687477 |
| NHL | 40/78 (51.28%) | 29/59 (49.15%) | .248325 | .689723 |
| NFL | 22/31 (70.97%) | 20/27 (74.07%) | .182547 | .537237 |
| NCAAB | 261/341 (76.54%) | 149/202 (73.76%) | .178990 | .530406 |
| NCAAF | 9/15 (60.00%) | 6/11 (54.55%) | .226149 | .637901 |

NBA and NHL combined 58 incorrect /121 observed lock games. NBA confidence 61.54% vs accuracy 54.84% (+6.70pp), NHL confidence 56.63% vs 49.15% (+7.48pp), no statistically clear advantage versus fixed .5 probabilities in sport-specific day-block intervals. Same-event 361 games, original 237→locked 238 (+.277pp, Role06 day-block CI −1.81 to +2.27pp; independent alternative −1.77 to +2.27pp), NBA 36→34, NHL31→29. No causal lineup/goalie/rest/feature availability proof or eligible historical odds. Cumulative diagnostic accuracy rose from yesterday, but this is sample composition, not changed model or proof improved prospective accuracy. Previous exact observed lock 215/333=64.56%, current 238/361=65.93%. Strict publication-verified locks 0.

## Separate fixed-form research: executed

Pinned model SHA 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46, capture wrapper 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb; 25+15 regression/unit tests pass. Repeated archive replay SHA c77dc3b896a8a46eef8e8789c4846c216619b80b6997a2d81a4c2093f43a5797 byte-identical. Research only, no new fit. Prior v1 2/2 and legacy v2 immutable captures graded with current exact finals; no new capture, no pooling versions. Exact p=.5 ties half-credit.

| Cohort | N | Fixed form accuracy | Champion accuracy | Fixed LL/Brier | Champion LL/Brier |
|---|---:|---:|---:|---:|---:|
| Original archive | 213 | 69.72% | 70.42% | .585131/.200949 | .554486/.189749 |
| Observed locks | 188 | 67.82% | 69.15% | .596438/.206906 | .558908/.192224 |
| Dec27 two-event captured v1 | 2 | 50% | 50% | .949523/.370114 | .734091/.269944 |
| Legacy v2 capture | 56/140 | 69.64% | unavailable | .584628/.202773 | unavailable |

Legacy 28 new unique graded, 84 pending, 2 ties in cumulative 56, old 28 identical except final-export timestamp, zero removals; new per sport NBA4/NCAAB14/NFL1/NCAAF2/NHL7. v1 overlapping 2 events not pooled. Legacy probabilities numerically matched v1 formula, NOT proof of v2 source. V1 prices older than strict 30min and bookmaker update absent; no strict paired prices. No strict walk-forward original proof, ROI/drawdown, official score or promotion.

## Separate supervised feedback (approved research only)

Executed exact pinned standard-library script SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1 at actual as-of 07:07:24Z; self-test 9/9. Reused 60 verified prior manifest entries, added 34 fresh actual successful backend log proofs, 94/94 receipt/gzip pairs independently checked, 0 invalid manifest entries. Manifest SHA 31e2a1244b8afb8ee8202fa69185b89548311b256b29650c98b7285e020a64f1; feedback SHA af134aef1fafadaf34630a449d937c90bd519fba139440912bade313b9360d72. 86 unique eligible labels, up 28, including first 14 NCAAB. 24-hour embargo and min 200 per sport/model plus 30 each class unchanged.

| Sport | Unique matched | Embargo-ready (home wins/losses) |
|---|---:|---:|
| NBA | 27 | 23 (13/10) |
| NHL | 25 | 18 (14/4) |
| NFL | 13 | 12 (6/6) |
| NCAAB | 14 | 0 |
| NCAAF | 7 | 5 (2/3) |

No fit, coefficients or paired OOS results; no inference of improved accuracy. 94 all history/outcome FRESH, 13212 rejected occurrences, 13102 T−4h window and 110 publication after cutoff; repeated archive appearances, not unique games. 39668 invalid label appearances missing home_id; 422 distinct events unchanged: NCAAB302 NBA52 NHL43 NFL16 NCAAF9. Root's independently executed source_identity_scope.py clarifies previous cutoff diagnosis: all 3560 missing cutoff appearances were 3520 UNAVAILABLE / INSUFFICIENT_TEAM_HISTORY (57 unique NCAAB events) and 40 NO_LOCK (25 overlapping events), **0 genuine RESEARCH_FORECAST rows missing cutoff**. Do not report the 57 as faulty active forecasts, or backfill missing times. Focus on prospective eligibility/availability and authentic historical identities.

## New timing and archival diagnosis for operational Agent08

Root ran snapshot_diff.py, lock_transition.py, quarantine_recheck.py and incremental_lock_audit.py on exact immutable inputs. Original 730→795 (+65 pending); 28 previous pending settled 23 correct/5 incorrect. Locks 472→501 (+29: 23 correct,5 incorrect,1 pending). No removals, probability changes or newly decided→pending. Former 12 original and 8 locked quarantine cases still graded 9/12 and 5/8 correct but all 20 exact schedule/orientation matches absent. Exclude, no retroactive edits.
- **All 29 new locks were LATE.** Nine confirmation batches. 29 ordered pre-cutoff observations, 28 in T−4h window, all 29 confirmation after T−60; delay min 68.637s, median 973.625s (16.23min), max 1906.297s (31.77min); none after actual start, zero publication-verified. New by sport NCAAB15 NHL7 NBA4 NCAAF2 NFL1. 5 timestamp-timely cumulative unchanged, 202 late, 294 missing, 58 post-start; 0 strict timely published. Actual publication of snapshot does not prove timely individual lock publication. Agent03/01: trace deadline finalization/dispatch batches, not rewrite history. 
- [Backend receipt](https://github.com/edubcnb-blip/quantnotpruvate/blob/069442578430005ecb1ce9c42d31e915e4a08c1b/research_state/backend_runs/2026-12-29/52464964981.1.json), job 162302630745 actual verification 06:32:55.1910852Z. Receipt blob eec85509b8f64590d699fb093599f2685c52bf65; gzip blob 96627d97570fffcdf1448ad2551e6778c07719f5 SHA 0ad8a7f185acd8df06f2942ffe79ae08b75030db198c6da15ea7667023c2a627 verified against raw bytes/tree, outcome and finals SHA agree. 202 winners, 17 current ML quote pairs, 726 totals/66 priced, 0 player offers. Current market coverage is not historical matched odds.
- Reproduce source hashes in pins.json, exact prior Dec28 inputs detailed in previous report. All audit commands are read-only; no private ledger used.

## 07: official competition and task handoff

Role07 ran 58 local checks (25+15+9+9), independently reproduced 1,296 probabilities and matched 156 metrics/CI fields to 1e-12, fixed-form bytes exact and separate prospective/legacy grades equal excluding actual execution timestamps. Independently verified all 94 feedback archive time/hash gates, 3 selected fresh proof lines and actual remote receipt/gzip; feedback output bytes identical. No actual original frozen Challenger artifact/hash/cutoff; 0 eligible strict paired games, 0 qualifying blocks. Six paired metrics and weighted scores remain null for both. Pre-registered weights retained log loss25%, Brier20%, ROI20%, accuracy15%, calibration10%, drawdown10%. No reweighting, no scores on missing evidence, no promotion. Dec28 prior scorecard blob 69dc31442bfc06e6b1724ee0f4835bd6ed6585bc; protocol 064417a531ca8278b98e297b197063fc099723d6. Prior missing Dec25 report remains disclosed. Prior 4 run objects preserved exactly; append only.

Exact source register historical 82 IDs (13 Complete/55 Open/10 Partial/4 Blocked historical labels only). Intake read; no register write or all-82 completion assertion. Task evidence includes exact 30 IDs 05.01–10, 06.01–10, 07.01–10, with scoped research passes and publication proof, not production certification. 
- 05.01–09: authentic original pre-existing byte/hash/cutoff archive, matched time/event/odds. 30–60min investigation after access, eligible replay 1–2h after evidence ready; otherwise ETA unknown. New V4 cache/storage and 28 logged pairs show separate path operates; not original recovery. Never substitute or retrain.
- 06.03/.04/.07–08, 01/03: 29 late confirmations need deadline-batch evidence and prospectively verified publication (1–3h engineering + live observation when separately authorized). Original historical team IDs missing for 422 events; collect actual provenance or exclude, no reconstruction (1–3h when source evidence available). NCAAB fresh data improved label coverage, no training yet. NBA/NHL rest, injuries, goalie/lineups, odds and verified feature availability (2–4h after real data). 
- 05 separate research: grade 84 pending as genuine finals arrive (15–30min); no pooling overlapping captures. Tighten price gate to <=30min only under separate owner-approved version, not edit frozen captures.
- 07: require >=200 paired unique events per sport and >=20 UTC days, >=90% paired coverage, >=100 settled paper tickets/model across >=20 days, two qualifying non-overlapping blocks, statistically credible superiority, explicit owner approval. 1–2h evaluation after data; no ETA for missing prerequisite acquisition.

Agent08 handoff is this append-only report plus role-specific evidence; actual remote readback and publication receipts documented separately.
