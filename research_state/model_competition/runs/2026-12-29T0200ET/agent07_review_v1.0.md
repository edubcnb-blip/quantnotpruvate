# Agent07 independent validation — 2026-12-29 02:00–03:00 ET

**Assignment:** independently verify frozen Champion and Challenger evidence, maintain the registered cumulative scorecard, and separately rerun the fixed-form/no-fit and feedback research. I ran independently of 05/06, with immutable shared input pins. No repository writes directly by this role, production changes, new original-model training, private betting records, paid services or promotion. No score inferred for missing evidence.

**Decision: HOLD Champion v1.6_raw. Zero strict paired games; both weighted scores null.** There is NEW genuine shadow-log evidence, not genuine recovery of the original frozen artifact: the previously created distinct Dec28 cache yielded 28 log-only matches. The 28 cannot be used for original Challenger evaluation. No superiority or switch supported.

## Immutable inputs and prior history

Main `069442578430005ecb1ce9c42d31e915e4a08c1b`, all files pinned to that snapshot; verified Git blobs and SHA-256:

| Source | Git blob | SHA-256 |
|---|---|---|
| models.zip | 3e2fc6142bf899b62d6f4d11f18c544c2d825815 | 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338 |
| public/outcome_predictions.json | 8b29b980bb1e9ed62b0a1354946361e3487c6fdf | e130b48f5b0ea60dfd2fb49c64dd9a6967a08d6c152dc2ec42efac18df5561b7 |
| public/historical_results.json | 42e855dd9acabb0471b7d63b3b72d7cc7a5599c5 | 03451cf79e522a8a668e802dd8ca87ad5d19db96fa3a01a345b35f01686b0bf0 |

Exact Dec28 reports commit `f7cce8b49c9db2222e3a5716df2b4596f127cf93`; raw prior scorecard Git blob `69dc31442bfc06e6b1724ee0f4835bd6ed6585bc` matches local prior bytes. Protocol blob `064417a531ca8278b98e297b197063fc099723d6`, registered commit `a8d653515eb1ee1065e2fb5bff3f8c947cf25316`. Connector and raw readbacks verified. Prior Dec24/26/27/28 four run objects remain **serialized byte-identical** in this fifth appended run; Dec25 missing historical run remains explicitly missing. No recreation. Local new scorecard SHA-256 `3d120185fb19a19b8a31b6d7825ba0dd6b4e9ddee22faa7969f7c723b946d958`, Git blob `bb5bb50f31a5d691ae2d04e8b2491f89424e459d`. Root alone publishes/reads back.

## Champion independent replay

Replayed 795 original + 501 observed-lock rows = **1,296/1,296** at tolerance 1e-10, max error 2.22e-16. No probabilities fitted. Model SHA unchanged and archived claimed source cutoff 2026-12-01T03:00Z; original training lineage and point-in-time features remain uncertified. Export 2026-12-29T06:32:28.983421Z had 202 available research forecasts of 234 rows. Exact source identities and verified final rows filtered; no duplicate row keys. 156 independent metrics/CI endpoint comparisons matched role06 at tolerance 1e-12.

| Sport | Original diagnostic W/N | Accuracy | Brier / log loss | Observed lock W/N | Accuracy | Brier / log loss |
|---|---:|---:|---:|---:|---:|---:|
| NBA | 61/98 | 62.24% | .235063 / .660886 | 34/62 | 54.84% | .247679 / .687477 |
| NFL | 22/31 | 70.97% | .196950 / .573549 | 20/27 | 74.07% | .182547 / .537237 |
| NHL | 40/78 | 51.28% | .255995 / .706330 | 29/59 | 49.15% | .248325 / .689723 |
| NCAAB | 261/341 | 76.54% | .164695 / .497174 | 149/202 | 73.76% | .178990 / .530406 |
| NCAAF | 9/15 | 60.00% | .216447 / .618954 | 6/11 | 54.55% | .226149 / .637901 |
| Total | 393/563 | 69.80% | .192748 / .562098 | 238/361 | 65.93% | .203822 / .587207 |

Original ECE .049705; observed-lock ECE .069890. Original accuracy UTC-day block CI [65.58%,74.95%], observed lock [60.84%,72.94%] (10k fixed seed 20261224). Same 361 events: original 237/361 vs observed lock 238/361; delta +0.277pp, 95% [-1.770,+2.273]pp. No evidence stage superiority; overlapping cohorts/dates, not new independent qualifying blocks. NBA/NHL weak 34/62 and 29/59 (58 combined misses over 121 events), not causal proof of feature inadequacy. Observed-lock 65.93% vs yesterday 64.56% is incremental descriptive archive change, not model enhancement.

Exclusions original 24 unverified/absent final, one score mismatch/tie, 207 not binary graded. Observed-lock 113 outside capture window/policy, 20 unverified/absent final, 7 not binary graded. Only five timestamp-timely and **zero** verified immutable lock publications; 202 historical LATE (up 29), 294 missing confirmation. No odds/quote fields in locked rows. Latest observed current-run moneyline pairs 17, not matched contemporaneous historical settlement; no ROI or drawdown. Root execution audit identifies all 29 new locks confirmed after cutoff, median delay 973.625 s, no verified publication; this is a distinct issue from feedback forecast receipt timing. No retrospective lock reconstruction.

## Original frozen Challenger vs newly trained cache

Read-only exact-key cache inventory after Dec28: only model `omniquant-v4-trained-2026-12-28` (id 12849107581, 635328 B, created 2026-12-28 05:13:29Z) and audit `omniquant-audit-archive-52229512579-1` (id 12849075850, 2799 B). Latest V4 run [52312534408](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52312534408) window job 161786460103 at 14:12:57Z says outside approved overnight, training deferred; verify/train skipped. No original bundle bytes, original hash/cutoff, or byte-access proof. The Dec28 prior exact evidence proved fresh Torch-enabled training (run 52229515327, Dec28 05:13:03Z) and cache save; today latest backend [52464964981](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/52464964981) job 162302630745 restored same dated keys 06:31:46/47Z.

Actual backend log at **2026-12-29T06:32:48.6970198Z V4_SHADOW** reports 117 shadow rows and new matches, `production_selected=0`, unchanged production. Public log output ONLY (not verified row-level replay or original-model performance); four sporting cohorts include TORCH. NCAAF separately lacks Torch but still belongs to the distinct new trained cache, not original.

| Sport | Shadow-log pairs | Champion acc / LL | New-cache shadow acc / LL | Original frozen qualifying pairs |
|---|---:|---:|---:|---:|
| NBA | 4 | 75% / .547040 | 75% / .578351 | 0 |
| NCAAB | 14 | 100% / .192054 | 100% / .141293 | 0 |
| NFL | 1 | 100% / .098546 | 100% / .347581 | 0 |
| NCAAF | 2 | 50% / .685135 | 50% / .703738 | 0 |
| NHL | 7 | 57.14% / .652909 | 57.14% / .779256 | 0 |

All five review=false, no CI, no calibration samples, no verified same common odds/risk, no frozen hash or full lineage. Do not pool model sets or label these 28 as original competition evidence. Executable original gate exit 2: no original authenticated bundle/hash/cutoff or eligible common research rows; explicit no private ledger path passed (not accessed). Prior historical strict result remains zero. No workflow dispatch/training.

## Separate fixed-form and captures

Pinned model Git blob 40ed3bec7cb76d4d01e20241f46005abb53563a7 SHA-256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46, wrapper blob fc4ddabed04eeceebe1901e97aaa0f9dbde89f06 SHA-256 9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb. Remote connector exact pins and local hashes matched. 25 fixed-form +15 prospective unit tests pass. Independent archive results byte-identical to 05; v1 and legacy grade JSONs equal except actual execution timestamps.

| Cohort | Games | Fixed form accuracy | Champion accuracy | Fixed/Champion Brier | Fixed/Champion LL |
|---|---:|---:|---:|---:|---:|
| Original | 213 | 69.72% | 70.42% | .200949/.189749 | .585131/.554486 |
| Observed lock | 188 | 67.82% | 69.15% | .206906/.192224 | .596438/.558908 |

Observed-lock sport counts NBA37 NFL14 NHL36 NCAAB90 NCAAF11. Diagnostic legacy model uses half-credit ties. Prospective v1 unchanged two graded, 50% each; two common quotes older than 1800s and no bookmaker update timestamp, 0 strict market pairs. Legacy capture 56 graded (+28), 84 pending, half-credit accuracy 69.64%, Brier .202773, LL .584628, 2 ties; no Champion comparator carried in that payload; **not** demonstrated comparative improvement. All 140 legacy probabilities formula-match v1 max error 2.22e-16; this is not v2 source hash proof. Two overlapping events between captures; never pool or double-settle. Original V4/strict score remains null, no ROI/drawdown.

## Separate supervised feedback (research only)

Immutable script SHA dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1, Git blob 559d1ac9aa63de49d005c804f8247ae9b78f1a33, remote/local matched. 9 self-tests passed. Manifest exact previous 60 entries +34 fresh logs =94 unique receipt paths. Prior manifest Git blob 5f792cbc4f7ea249e100fa8b4029f1d9f76012e1 matched old bytes. New manifest SHA 31e2a1244b8afb8ee8202fa69185b89548311b256b29650c98b7285e020a64f1. Direct independent readback of fresh first/middle/latest job logs (161573865300,161958037052,162302630745) and remote receipt/gzip bytes at their exact commits; all exact. All 94 cached pairs validated independently via Git blob, receipt snapshot SHA, receipt scope, capture and exact publication time. No old 40-job log sweep. Latest actual publication at 2026-12-29T06:32:55.1910852Z at pinned main (receipt 52464964981.1.json, blob eec85509b8f64590d699fb093599f2685c52bf65).

Actual --as-of 2026-12-29T07:07:24Z independently reran pinned implementation, output byte-identical to 06 SHA af134aef1fafadaf34630a449d937c90bd519fba139440912bade313b9360d72. Independent duplicate and ordering checks match all 94 receipt pairs and 86 distinct forecast/final matches; no duplicates, all publication before actual T−60, prior final availability embargo checked.

| Sport | Verified labels | 24h embargo-ready | Away/home classes | Largest earlier training slice at historical evaluation |
|---|---:|---:|---:|---:|
| NBA | 27 | 23 | 10/13 | 12 |
| NFL | 13 | 12 | 6/6 | 4 |
| NHL | 25 | 18 | 4/14 | 12 |
| NCAAB | 14 | 0 | 0/0 | 0 |
| NCAAF | 7 | 5 | 3/2 | 5 |

200/sport and model hash, 30/class minimum gates unchanged. No fit, no coefficients, no walk-forward scored cases; no improvement claim. Occurrences 13,212 forecast rejections, 3,560 invalid forecast rows, 39,668 invalid final rows; repeated snapshots not unique events. Root supplementary scope identified no actual RESEARCH_FORECAST lacking cutoff; those missing cutoff records are 3,520 UNAVAILABLE and 40 NO_LOCK NCAAB records, not 57 missing operational forecasts. 422 unique historical team identity gaps remain a prospective feed-quality repair opportunity. Never reconstruct them or use unverified labels.

## Normalized scorecard and acceptance IDs

Existing fixed weights 25 log loss /20 Brier /20 ROI /15 accuracy /10 ECE /10 drawdown. Nine normalization assertions pass: missing metric/gate/null/NaN must prevent score, fixed clipping scales, no reweight. Protocol requires >=200 unique pairs, >=20 UTC days, >=90% coverage, >=100 settled eligible paper bets/model; two nonoverlapping qualifying blocks, positive statistically credible composite, lower LL, Brier/ROI/drawdown guardrails, owner approval. None satisfied as a full set. Both models six metric components + total remain **null**, matched games 0 every sport, blocks 0. No favorable label or feedback sample substitutes.

| Task | Result / evidence |
|---|---|
| 07.01 | Verified existing protocol exact blob and 9 score checks. |
| 07.02 | Scoped pass: 1296/1296 replay, 156 fields, no mismatches, strict eligibility not established. |
| 07.03 | BLOCKED: genuine original frozen artifact/hash/cutoff inaccessible; distinct newly trained cache's 28 shadow rows excluded. |
| 07.04 | BLOCKED: zero original matched eligible dataset. |
| 07.05 | PARTIAL: exact diagnostic event/final filtering, five timestamp-timely, zero lock publication verified, current 17 quotes not historical common prices; feedback receipt-time evidence separately validated. |
| 07.06 | PARTIAL: 10k fixed-seed UTC-day bootstrap descriptive, no common-model paired superiority CI. |
| 07.07 | New immutable local scorecard with 4 exact prior run objects; remote publication/readback pending coordinator. |
| 07.08 | BLOCKED: no eligible model comparison by sport. |
| 07.09 | PARTIAL: requirements and rollback evidence gate; no qualified promotion or deployment. |
| 07.10 | Recommendation issued HOLD; Agent08 reviews/accepts final publication, no switch. |

Actionable blockers (ETAs conditional, not repair claims): 05 recover genuine frozen bundle+manifest/cutoff and research capture proof from authorized original storage (unknown ETA pending owner/access; 15–30 min hash/lineage verification once accessible). 03/06 improve prospective cutoff-finalization verification and immutable publication (1–3 h scoped evaluation, separate authorized repairs), preserve stable historical identities prospectively (1–3h engineering estimate). 05/07 require contemporaneous <=1800s matched prices with provider update/settlement and original common data (data accumulation time unknown); fixed-form market freshness separate 30–60min inspection. Supervised feedback repeat existing scheduled collection until sample/class gates, no new schedule. No claims of strict score before all prerequisites.

## Actual execution and immutable readback instructions

All executions local from workspace root; 25 +15 +9 feedback tests +9 score assertions = **58 checks**, gate 2 intended, plus independent 156-field crosscheck and all 94 receipt/time-gate checks. Shell tail command's final display syntax initially returned exit1 after successful tests/grades; inspected each test log separately and confirmed OK. No hidden failed test, no false cumulative. Actual commands:

```sh
python dec29/agent07/independent_replay_qa.py dec29/inputs > dec29/agent07/qa_replay.json
python dec29/agent07/check_frozen_challenger.py --bundle dec29/agent07/original_recovery_inputs/bundle.joblib --manifest dec29/agent07/original_recovery_inputs/manifest.json --ledger dec29/agent07/original_recovery_inputs/no_private_ledger_provided.json --evidence dec28/agent05/challenger_report_v1.0.json
python -m unittest discover -s dec28/agent05 -p 'test_agent05_form_challenger.py' -v
python dec28/agent05/agent05_prospective_capture.py test
python dec28/agent05/agent05_form_challenger.py dec29/inputs/outcome_predictions.json dec29/inputs/historical_results.json --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 --outcomes-sha256 e130b48f5b0ea60dfd2fb49c64dd9a6967a08d6c152dc2ec42efac18df5561b7 --finals-sha256 03451cf79e522a8a668e802dd8ca87ad5d19db96fa3a01a345b35f01686b0bf0
python dec28/agent05/agent05_prospective_capture.py grade --capture dec28/agent05/capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals dec29/inputs/historical_results.json --finals-sha256 03451cf79e522a8a668e802dd8ca87ad5d19db96fa3a01a345b35f01686b0bf0 --source-commit 069442578430005ecb1ce9c42d31e915e4a08c1b --output dec29/agent07/qa_capture_v1_grade.json
python dec28/agent05/agent05_prospective_capture.py grade --capture dec28/agent05/inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals dec29/inputs/historical_results.json --finals-sha256 03451cf79e522a8a668e802dd8ca87ad5d19db96fa3a01a345b35f01686b0bf0 --source-commit 069442578430005ecb1ce9c42d31e915e4a08c1b --output dec29/agent07/qa_legacy_v2_grade.json
python dec28/agent06/supervised_feedback.py --self-test
python dec28/agent06/supervised_feedback.py --manifest dec29/agent06/feedback_manifest_2026-12-29.json --cache dec29/agent06/archive_cache --inspect --output dec29/agent07/feedback_inspect_independent.json
python dec28/agent06/supervised_feedback.py --manifest dec29/agent06/feedback_manifest_2026-12-29.json --cache dec29/agent06/archive_cache --as-of 2026-12-29T07:07:24Z --output dec29/agent07/feedback_independent.json
python dec29/agent07/qa_feedback_time_gates.py dec29/agent06/feedback_manifest_2026-12-29.json dec29/agent06/feedback_manifest_seed.json dec29/agent06/archive_cache dec29/agent07/feedback_independent.json --as-of 2026-12-29T07:07:24Z > dec29/agent07/qa_feedback_time_gate_validation.json
python dec29/agent07/qa_crosscheck.py dec29 > dec29/agent07/qa_crosscheck.json
python dec29/agent07/append_scorecard.py dec29/agent07/prior_scorecard.json dec29/agent07/qa_replay.json dec29/agent07/qa_challenger_gate.json dec29/agent06/archive_cache/069442578430005ecb1ce9c42d31e915e4a08c1b/research_state/backend_runs/2026-12-29/52464964981.1.json > dec29/agent07/cumulative_scorecard_v1.0.json
```

Independent evidence SHA-256:
- `qa_replay.json`: `4f6628b8ae57a2c5d7176f071750b75b4d20c8c160178e22ee8df16b0f2291bf`
- `qa_challenger_gate.json`: `2a96cf93c9787a0b46f779ee0eb930ad24897d675a4bfe2b46ffc2b3eb750e3d`
- `qa_original_fresh.json`: `c4de2e79eec6bc78ec4dddc96bceda412d9bbc7e072a2f17d1f4337cfef558ac`
- `qa_fixed_form.json`: `c77dc3b896a8a46eef8e8789c4846c216619b80b6997a2d81a4c2093f43a5797`
- `qa_capture_v1_grade.json`: `cca03e0b8d3459c11125414c4374bff0b59245e67a3f8b6b048a29d3710b5e63`
- `qa_legacy_v2_grade.json`: `c389fbfc00119548476a3756867512b4d8ba47901ca055aa1650a06ca0ab6a1e`
- `qa_feedback_selected_readback.json`: `3e9d22a353ad3efcb2ccce41806676ba23532750bb40f07533f2393e3d9986fe`
- `feedback_independent.json`: `af134aef1fafadaf34630a449d937c90bd519fba139440912bade313b9360d72`
- `qa_feedback_time_gate_validation.json`: `1b79d6fac83860b171401d89df0a316b697b9eb3b6d131fe3db30847187b5bc5`
- `qa_crosscheck.json`: `9eb86fe10f1ff1e020da36e65b8ce7957dde560f549d1524f11da7ca32896e55`
- `cumulative_scorecard_v1.0.json`: `3d120185fb19a19b8a31b6d7825ba0dd6b4e9ddee22faa7969f7c723b946d958`
- `independent_replay_qa.py`: `e2b3a8b78fe86698b44e1cf6d5b71a7fcd3d2a19ecfb390aa7214405495872ce`
- `qa_crosscheck.py`: `5bba7140a623b8559a4df257de68fa0ed07efb3f3b625a9567499ed1b96d0e0f`
- `qa_feedback_time_gates.py`: `9b255f121eeba587940fba08aa224dc56b265d6519823755826cc3803e7cd6f8`
- `append_scorecard.py`: `62717bccd3548347a9071d181bdd35904ed85c8de07aad8f1d2a9df4022bbc3d`

Handoff to Agent08 via coordinator for exact remote append/readback; no Agent08 acceptance claimed.
