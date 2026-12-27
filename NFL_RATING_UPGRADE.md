# NFL rating component — Dec 27, 2026

## Decision
**Do not alter Champion or deploy this component to live forecasts based on this evidence.**
The new calculation is an independently callable, offline candidate feature for improving Champion,
not a replacement production model or a change to frozen Challenger.
The tested 20% blend retained 15/20 winner calls but worsened both Brier and log loss.
The standalone rating component went 10/20.

## Actual code audit
- Champion NFL is archived v1.6_raw RandomForest (outcome_engine.py), eight inputs:
  home/away win rate, average margin, differences, and sample counts. The archive is
  uncalibrated and its original training provenance is uncertified.
- free_sources.py already checks NFL schedules using nflverse, not historical rating training.
- overnight_backtest.py compares reconstructed models; those must not be relabeled Champion.
- PR 79 is a separate ML Lab effort, not a dependency or target of this component.

## Executable evaluation
Provide a local copy of a schedule CSV you are authorized to use; no download happens in this code.
```sh
python -m unittest -v test_nfl_rating_upgrade
python nfl_rating_upgrade.py --schedule /path/to/games.csv \
  --ledger public/outcome_predictions.json --output /tmp/nfl-rating-report.json
```
The input must carry at least game identity, season/week/type, day/time (ET), teams,
final scores, home/neutral location and ESPN ID. Code normalizes team relocation aliases,
keeps only complete observed score pairs, excludes ties from binary scoring and refits
at each weekly earliest kickoff minus one hour with a 24-hour score embargo.
Weekly fold cutoff uses schedule, not observed final outcome. The last ten years are
eligible, with a 1.5-year half-life applied in the decay variants. Fixed ridge penalty 12
is our own predeclared choice; the blueprint did not disclose its penalty.
Weighted training residual RMS is not a calibrated future error estimate.
No new source requests, no on-the-fly data download, no writes to production,
no automatic promotion, no private ledger input or output.

## Evidence
Aggregate results and input hashes are in research_state/nfl_rating/2026-12-27.json.
2022–2025: 1,136 non-tied matched games, 3 ties, no skipped non-ties.
Decay improved Brier on each of the four seasons vs. unweighted ridge.
Best raw win accuracy was learned-home variant, 63.03%; best Brier was decay, 0.23115.
These are historical results for this component, not a claim of verified
performance of the commercial blueprint or performance versus Champion over four years.
The actual Champion locked comparison independently matched event ID, start,
teams and scores against schedule and identity-verified results: 20 non-ties, 1 tie.
Champion 75% / Brier 0.19523 / log loss 0.57340; fixed 20% blend 75% / 0.19925 / 0.58548;
rating alone 50% / 0.25472 / 0.70247. No evidence for activation.

## Source and limits
Source: Lee Sharpe, nflverse/nfldata, data/games.csv, blob d620d9f2735ed3d54f157799fec080996c79d3c2.
Publicly readable and no key; current snapshot is not a certified point-in-time archive.
Historical scores only, no odds inputs. Direct nfldata repository LICENSE was not found;
redistribution/continued public ingestion rights need clarification before use in production.
No raw dataset or locked rows are committed. Only code and aggregate scorecard.
No tested claim of profit, closing line value, or calibrated probabilities.

## Next gate
Retain recency-weighted opponent adjustments as a candidate feature; future evidence must
use untouched forward locks and an identity-verified archive with identical cutoff rules,
compare to original Champion on matched events, and improve probability loss without
degrading coverage/accuracy. Do not optimize weight on these 20 games.
Any production wiring requires separately validated improvement and midnight–4 AM Eastern
maintenance authorization. No dependence on frozen Challenger or PR 79.
