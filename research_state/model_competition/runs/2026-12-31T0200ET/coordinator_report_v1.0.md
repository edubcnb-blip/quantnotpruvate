# Agent08 handoff — independent OmniQuant model competition, December 31, 2026 ET

**Decision: KEEP CHAMPION official; NO PROMOTION.** Original frozen Challenger is still blocked. The distinct December28 replacement has expired and was not selected. Three genuinely independent role agents 05, 06 and 07 executed, with coordinator verification and append-only publication. No main, production, register, model or private-ledger edits, paid calls, wagers or original-model training. All task execution in the 02:00–03:00 ET window.

## Immutable input pins

Main: [fbdbf1f8b089e9b533d50e03098f507f620d914b](https://github.com/edubcnb-blip/quantnotpruvate/commit/fbdbf1f8b089e9b533d50e03098f507f620d914b); prior competition head 443e6d14744d6ea5734d43fb2e5f405d8976f5db. Previous dated readback preserved. Four exact input blobs and SHA-256 independently verified (pins.json). Forecast snapshot 01:46:59 ET, finals 01:47:18 ET. Champion model archive SHA-256 unchanged `60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338`. Exact original training lineage remains uncertified.

## Agent05 — frozen Challenger and separate diagnostics

Original artifact bytes/hash/cutoff unavailable; existence elsewhere unknown. Scoped fresh cache/release and workflow checks found no new genuinely frozen artifact since Dec30. Existing Dec28 replacement cache ID12849107581 and audit archive12849075850 restored; source MAX_AGE 48h expired Dec30 05:13:03Z. Workflow run 52753252182/job 163275240419 skipped training and verification at 12:48Z; no inference from green gate. Three recent backend runs still show 109 cumulative log-only paired grades, no new matched grade, 0 selected; latest [52918215689](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52918215689), job 163831792143. It ran 99 backend tests (not independent-agent tests). Exact package hash/cutoff/row-level odds and replay inaccessible, so exclude all replacement outputs from the original official score. Four replacement sport model sets include Torch. Do not pool prior logs.

|Sport|Pairs|Champion accuracy|Dec28 replacement accuracy|Champion Brier/LL|Replacement Brier/LL|
|---|---:|---:|---:|---:|---:|
|NBA|13|10/13 76.92%|9/13 69.23%|.185287/.556603|.201044/.584945|
|NHL|18|11/18 61.11%|10/18 55.56%|.237676/.667791|.305073/.823173|
|NFL|1|1/1 100%|1/1 100%|.008807/.098546|.086204/.347581|
|NCAAF|5|3/5 60%|2/5 40%|.228185/.648015|.309087/.823239|
|NCAAB|72|60/72 83.33%|59/72 81.94%|.123197/.389371|.109113/.352247|

All cohorts KEEP_CHAMPION; no reviewed eligible cohort or calibrated row/CI. NBA/NHL replacement worse on all three reported metrics. No strict historical OOS certification; prior Dec28 holdouts are candidate methods only.

## Agent06 — independent frozen Champion replay

1,632/1,632 archived numerical probabilities reproduced (990 original plus 642 locked rows, not independent games), max absolute error 3.33e-16. 702 original diagnostic grades; 499 eligible observed locks; 57 new in each; no prior eligible prediction/label revisions. 494/702 original (70.37%), 341/499 observed (68.34%) compared with 300/442 (67.87%) yesterday. These are chronological archived diagnostics, not strict proof of training walk-forward, original artifact competition, published locks or ROI.

|Sport|Original diagnostic|Eligible observed lock|Observed Brier/LL|Observed mean confidence|
|---|---:|---:|---:|---:|
|NBA|73/113 (64.60%)|46/77 (59.74%)|0.235914/0.663199|61.33%|
|NHL|50/94 (53.19%)|40/75 (53.33%)|0.246987/0.686983|56.49%|
|NFL|22/31 (70.97%)|20/27 (74.07%)|0.182547/0.537237|69.31%|
|NCAAF|12/21 (57.14%)|11/17 (64.71%)|0.202694/0.590440|62.09%|
|NCAAB|337/443 (76.07%)|224/303 (73.93%)|0.179941/0.531849|71.21%|

NBA confidence 70%+ observed 10/12, below 60% 23/40; NHL below 60% 30/57 and no observed 70%+ sample. Compared on same 77 NBA events originals 48 correct versus locks 46, same 75 NHL originals 41 versus locks 40; neither difference statistically credible. NBA/NHL observed log-loss-vs-coin day-block intervals cross zero (NBA [-.09701,.03337], NHL [-.03831,.02874]). A higher cumulative accuracy is sample growth, not a changed model. 35 ordered timestamp-timely locks overall, 34 graded diagnostically eligible; zero verified timely publication. No historical matched dated odds or settled prices; ROI/drawdown cannot be certified.

Newly verified first-receipt forecasts: +57, with all prior 166 records unchanged. By league, correct counts on newly graded forecasts NBA5/6, NHL4/5, NCAAF3/3, NCAAB29/43, NFL0 added. Actual loss reviews: Philadelphia incorrectly favored at Phoenix (53.65% late observed forecast); first published matchup context favored Phoenix in last-ten win rate by 20 percentage points and rest by 25 hours. Seattle incorrectly favored at Vancouver (58.93% late observed); Vancouver had 24.1h more rest but other measured directions did not support switching. The relevant lock confirmations were late and both lack verified lock publication. These are missed pregame indicators, not proof either factor caused the loss; new samples do not support blindly weighting recent form (last-five direction only 2/4 NBA and 2/4 NHL on newly graded non-tied rows; Champion 4/4 on each). Details in Agent06 receipt incremental diagnostic.

## Agent05 fixed-form research and Agent07 ablation checks

Separate fixed-form v1 observed diagnostic 325 same games (Champion 71.38%, fixed form 67.85%); original 350 (Champion 71.14%, form 69.00%). Ties count half and cohorts overlap. 25 fixed-form tests, 15 capture/grade tests, 7 matchup tests passed. Regression outputs reproduced separately by Agent07.

|Sport|Observed games|Champion accuracy/Brier/LL|Fixed-form accuracy/Brier/LL|
|---|---:|---:|---:|
|NBA|52|61.54% / 0.234959/0.661397|65.38% / 0.229261/0.646954|
|NHL|52|55.77% / 0.248530/0.690229|51.92% / 0.260090/0.713602|
|NFL|14|57.14% / 0.214970/0.604737|64.29% / 0.256090/0.709453|
|NCAAF|17|64.71% / 0.202694/0.590440|47.06% / 0.251630/0.694869|
|NCAAB|190|80.00% / 0.160137/0.485044|75.00% / 0.175782/0.527155|

NBA fixed form is worth further independent research (52 same observed locks, all three diagnostic metrics improved), not the original V4 or proof of deployment readiness. NHL worsened; do not use a shared formula. V1 prospective 2-event capture settled unchanged, both models 50%, form worse losses. Legacy v2 137 graded, 71.53% with four half-credit ties, 1 pending, 2 ambiguous identity excluded; no verified exact v2 source or paired Champion. Never pool versions.

Separately: final-start-proxy H2H/recency no-fit research (24h embargo) NBA44: Champion 30/44, combined 30/44; just 10 recent-form and 4 H2H available, combined slightly worse losses. NHL41: Champion 24/41; H2H only 25/41, combined 24/41; just 1 recent-form and 3 H2H available; day-block loss interval spans zero. H2H small-sample shrinkage, no fitted weight/causal claim. 95/209 NBA/NHL finals missing stable IDs, never name-guess. See independent role evidence.

## Verified published forecast replay (distinct from final lock and strict competition)

Agent06 also replayed all 223 actually receipt-published eligible first pre-cutoff Champion forecasts against the exact recorded eight input features and frozen model archive; 223/223 match at 1e-10. Agent07 independently re-executed the same archive; its result bytes match Agent06 initial output. Agent06 final guarded rerun differs only in two per-sport maximum floating residuals (~1e-16); all other fields match. See receipt_replay_crosscheck.json. No new fit, no updated history at forecast time. Separate sport component hashes (NBA LR, NHL/NFL/NCAAF/NCAAB distinct RF components) and declared 2026-12-01 source cutoff (not independently certified complete training lineage) are in role06 evidence. Existing components use the same eight schema fields (win rate, scoring margin, derived differences, sample counts), not the requested distinct league feature sets. This is stronger forecast availability proof than retrospective observed-lock records, but it is not individual final-lock publication, odds proof or a paired original Challenger cohort.

|Sport|Published forecast accuracy|Brier / log loss|
|---|---:|---:|
|NBA|29/42 69.05%|.217582/.624973|
|NHL|24/41 58.54%|.244166/.681137|
|NFL|7/13 53.85%|.230302/.640972|
|NCAAF|9/13 69.23%|.201988/.592118|
|NCAAB|88/114 77.19%|.165397/.493614|

## Five independent sport research contracts and supervised feedback

Exactly **166 verified durable receipt pairs, 36 new**, 332 receipt/snapshot blobs, 225 eligible forecasts, 223 matched labels (+57), 1 pending and 1 conflicting. The pinned feedback script source hash `dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1`, manifest `94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0`. Fit command as of 07:08:18Z: no fit, all five sports below 200 mature labels per model hash and >=30 per class with 24h embargo. Coordinator independently re-read all 166 pairs, joined exact first pre-cutoff context: 223/223 recent-form and rest, 222/223 venue field groups. Two coordinator tests across each of five sport contracts passed (multiple assertions). No shared coefficients or cross-sport models.

|Sport|Verified labels|Mature 24h labels (home/away)|Additional mature labels needed*|Form/rest + venue coverage|Unverified advanced groups in archived team_stats|
|---|---:|---:|---:|---:|---|
|NBA|42|36 (23/13)|164|42/42|0: pace-adjusted efficiency, four factors, lineup availability|
|NHL|41|36 (24/12)|164|41/41|0: 5v5 xG/shot quality, starting goalie/GSAx, PP/PK|
|NFL|13|13 (7/6)|187|13/13|0: EPA/play/success, QB, pressure/turnovers, weather/special teams|
|NCAAF|13|10 (5/5)|190|13/12|0: EPA/success, schedule/conference, QB/roster, bowl opt-outs|
|NCAAB|114|71 (60/11)|129|114/114|0: pace/efficiency, four factors, opponent tier, roster availability|

*Minimum count shortfall only; class balance, embargo and walk-forward gates also required. Timing coverage is not proof these features were used by Champion. Five schemas remain separately evaluated; no new advanced-data source proof. Actual receipt-only direction checks (not probability fits): NBA last 5 24/30 vs Champion21/30; last10 27/35 vs24/35; venue31/42 vs29/42. NHL last5 14/33 vs20/33; last10 18/34 vs21/34; venue24/39 vs23/39. H2H >=3 prior eligible matches zero for every league. No transfer of weights across leagues. NCAAF venue direction excluded due to neutral venue. Agent07 independent validation checks separate probabilities, archived source timing, and no fit; see role report.

## Operational handoff for Agent08 — no production changes by competition agents

Current owner NBA/NHL trial is **not active** in pinned export. Current source only calls V4 transform if v4_promotion.json exists; no tracked approval path; reviewed-and-passed-cohort checks plus fresh package required. All 256 current future winner forecasts v1.6_raw; 270 total: NBA25/25, NHL27/27, NFL3/3, NCAAF11/11, NCAAB190/204 (14 explicitly insufficient history). No actual V4 selection or tracked separate owner-trial route is evidenced. Current NBA/NHL rows schedule-only, no verified game summaries/injury groups/confirmed lineups. A current schedule alone does not establish historical point-in-time evidence.

Verified backend archive receipt 52918215689.1 and gzip source digests match pin; immutable actual publication log 06:47:43.2924003Z. 27 moneyline quote pairs; 59/837 totals with actual decimal prices, 0 player offers. These are current research coverage, not settled historical prices. Three future report slots pending. The general archive proof does not verify earlier individual lock publication.

58 new locks: 48 LATE, 10 ON_TIME, 58 ordered pre-cutoff observed, 57 T-4h, none confirmed after start. Median confirmed delay improved from 973s yesterday to 74.51s; min -172.67s, max1872.52s. Still zero verified on-time publication; 642 cumulative records include 313 LATE, 294 missing confirmation labels, 35 ON_TIME, 58 legacy confirmed after start. 12 original and 8 lock quarantine rows unchanged and still fail exact finals schedule/orientation match. No probability changes/removals or grade reversions. Preserve history.

Actionable handoff/conditional ETAs:
- Agents01/03: verify and improve deadline-aware batches/individual durable lock publication. Engineering estimate 1–3h with separate authorization; real verification dependent on pregame receipt and not a certified fix.
- Agent02: recover verified stable IDs, NBA lineup/efficiency and NHL goalie/xG/special-team evidence, then league-specific NFL/NCAAF/NCAAB groups; 2–4h source and ingestion work once accessible; acquisition ETA unknown. No fabricated values.
- Agent05: genuine original bundle bytes, correct hash/cutoff/research archive access is external blocker (30–60min to verify after recovery; 1–2h eligible replay). Do not retrain original or use stale replacement. For separately authorized NBA/NHL trial, first obtain a genuinely fresh, verified package and independently test exact out-of-training records; trial not factual until routed in a separate TRACK_ONLY research export by authorized Agent08.
- Agent06/07: accumulate per-sport verified labels and common odds, then rerun isolated gates. Official protocol >=200 paired events per sport, >=20 UTC days, >=90% coverage, verified >=100 settled paper tickets/model across >=20 days; two qualifying nonoverlapping blocks, statistically credible superiority and explicit owner approval. No calendar ETA where prerequisite availability unknown.

## Agent07 recommendation

Prior six dated scorecard entries preserved; seventh appended; all original official paired metrics plus weighted scores remain null. Weights unchanged 25% log loss, 20% Brier, 20% ROI, 15% accuracy, 10% calibration, 10% drawdown. Missing evidence means no promotion; no renormalizing. Independent replay and cross-check of 156 fields plus separate research outputs. Role05 47 passing tests, role06 33, role07 65 checks/tests (some repeat the same suites; do not sum as distinct global tests). Role06 initially detected six stale fixture failures and one precision-only equality issue; corrected fixtures and tolerance checks, reran, no model edits. Exact 30 task register IDs (historical 82-row baseline 13 complete, 55 open, 10 partial, 4 blocked, not today's certification). Intake read, original register untouched. No claim of Agent08 acceptance; handoff ready for 03:15 ET acceptance. Verified remote readback appended separately.

## Independent reports
- [Agent05 report](agent05/challenger_report_v1.0.md)
- [Agent06 report](agent06/champion_report_v1.0.md)
- [Agent07 report](agent07/agent07_review_v1.0.md)
- [Cumulative scorecard](cumulative_scorecard_v1.0.json)
- [Task evidence](task_evidence_v1.0.json)
- [Reproduction](README.md) and [manifest](publication_manifest.json)
