# Agent 05 executable fallback — 2026-12-27 ET

**New model:** `challenger_form_fixed_v1`; research only. Frozen `adaptive_v4_shadow_1` remains separate and blocked by missing fitted model bytes, original hash and original cutoff/source lineage. The new candidate is NOT reconstructed V4, uses no training and requires no model cache or external libraries. Champion v1.6_raw, existing market benchmark, private ledger, production and promotion routing unchanged. Do not score the frozen competition using this substitute.

## Execution and evidence

- Fixed smoothed home/away historical win rates from existing archived pregame feature rows; Beta(2,2), no fit, no tuning, no labels or Champion probabilities used for its inference. The input archive has incomplete exact historical feature visibility/availability lineage; no full leakage-free certification. The first historical result is exploratory, not prospective performance.
- Independently enforce the expected Champion SHA and declared cutoff+24h, pregame prediction timestamp, lock observation T−4h to T−1h, distinct event/team identity, exact original/final-score/IDs, and exclude ambiguous event revisions. Only archived finals whose start predates both exports are considered. Final records are repository ESPN final scoreboard exports, not independently fetched official endpoints. Missing IDs are intentionally not filled from names alone.
- 25/25 unit tests passed; two full replays byte-identical. Both public source files retrieved at exact pin `f22e7108a1f217966050b552fe39add1dd03bddf` and SHA-256 verified against the prior report.
- 157 original and 132 observed-lock diagnostic games, **separate overlapping cohorts**. Of 183 snapshot rows, 140 eligible at original snapshot generation; 43 unavailable. These are diagnostic inference checks, not newly locked or released picks.
- On 132 observed-lock games: fallback 66.67% (ties receive half credit), log loss .601324, Brier .208547; Champion 68.94%, .572481, .197323. Do not promote. By sport and UTC day in report; all strict metrics, ROI and drawdown remain null. Chronological daily blocks do not constitute true walk-forward fitting/validation, verified publication or prospective coverage; no odds/time proof.
- Original/model archive recovery: previous reports show cache restore misses; additional filename searches of accessible Library and Google Drive for bundle.joblib, adaptive_v4 and Challenger returned no results. Not proof of absence from backups.
- Existing model/source artifact storage for the **new** candidate is durable, version-controlled Git source with immutable SHA and manifest, not a transient GitHub cache. No joblib deserialization. The original storage and hash remain unrecovered.

## Run now (Python 3, standard library only)

Use this research branch for the code and files from the pinned main commit as `outcome_predictions.json` and `historical_results.json` in a scratch directory (do not fetch live odds). The hashes are in `agent05_form_manifest.json`.

```sh
python -m unittest discover -s research -p 'test_agent05_form_challenger.py' -v
python research/agent05_form_challenger.py outcome_predictions.json historical_results.json \
  --model-sha256 92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46 \
  --outcomes-sha256 50398bca5f1b834b57c81382ceb4219c21fedec68e891a74e871c11b6bb2a9ef \
  --finals-sha256 cb1ff83ef58712c92ccff23e5b135387d913413be011b439701bc824501a7ef4
```

Exit 0 = nonempty diagnostic replay completed; exit 2 = input integrity or eligible-data blocker. For future snapshots pin the source commit, verify downloaded bytes against Git blob IDs, compute fresh SHA-256, then run with those hashes. Use identical event cohorts for both models, preserve report by date/source commit and do not pool overlapping cumulative samples. Agent07 should independently rerun model/test and verify exclusion counts, compare diagnostics and publish a separate fallback report; keep the original competition scores null until original model and strict evidence are available. Never modify original frozen model, launch training, deploy, place bets, read private data or use paid APIs.
