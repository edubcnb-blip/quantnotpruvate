# Independent audit: staged research (2026-12-22)

Phase 1 adds Brier, log loss, accuracy and sample counts on the same held-out
events, coin and historical home-rate baselines, data coverage and paired
day-block bootstrap intervals. Intervals are descriptive; fewer than ten days
are insufficient to report one. Prospective Torch summaries gain log loss
without modifying stored predictions.

Phase 2 adds an isolated schedule-aware feature candidate. Schedule start
counts/rest use prior starts independently of the 24h result embargo.
Training windows and candidate live inference anchor to the target game;
result availability is anchored to the forecast cutoff. Historical starts
are retrospective proxies, not timestamped historical schedules. The
candidate uses a one-hour lead in retrospective testing. Current forecasts,
weights, ledger version and public selections remain unchanged.

Offline commands (existing confirmed-final history required; no provider calls):

```
python -m unittest -v test_audit_foundations test_shadow_research
python overnight_backtest.py --days 365 --schedule-candidate --output overnight_state/audit_schedule_candidate_v1.json
```

Do not replace the existing backtest weights or publish this candidate as a
pick model. A 365-day request is not a guarantee of 365 days' coverage.
Report actual coverage per sport. Compare identical events and use a final
untouched holdout and timestamped schedule snapshots before promotion.
The candidate combines the schedule fix with a fixed lead; isolate the lead
and rest changes in additional ablations before claiming either alone improved
accuracy. Next: neutral-site/season-aware Elo, features and stacking only after
matched holdout validation; original Torch retained as legacy shadow evidence.
No bankroll, lock, worker, paid data or deployment changes in this phase.

## Consolidated batch (audit_batch_v1)

At the user's request, all remaining candidate code is built before one
consolidated validation. The nightly full audit at 00:15 Eastern restores
the existing private history cache, advances the separate three-year archive
cursor by at most ten dated-scoreboard calls plus five final-summary calls,
and then evaluates the batch once. The archive is cached independently;
no active model weight file, prediction ledger or dashboard selection is
replaced. Prior final-score conflicts are counted rather than overwritten.

- Advanced Elo: fixed initial per-sport home and margin terms, conservative
  season regression; unknown venue is explicit. Terms are unvalidated
  starting choices, not optimized ratings.
- Feature groups: schedule/rest, season/venue, opponent-adjusted score
  proxy and observed boxscore possession/efficiency (basketball), yards/play
  (football) and shots (hockey). EPA, xG, goalie/QB confirmations, weather
  and player availability require actual timestamped evidence; empty
  columns remain missing. Saved pregame injury reports yield counts of
  explicit reported statuses, never assumed confirmed lineups.
- Calibration and stacking: regularized, prior out-of-fold probabilities
  only, minimum 200 rows per sport; freeze second-level fit at holdout start.
- Torch: original model stays legacy research; new candidate selects epochs
  chronologically, then refits all eligible training data.
- Development-only ablations and candidate selection; fixed Dec 1
  retrospective holdout compares one selected model with the identical-game
  equal-weight baseline. This date overlaps the earlier audit's evaluation:
  it is not an untouched prospective holdout and cannot authorize promotion.
- Timestamped schedule/injury capture reuses the backend's existing free
  responses, with no extra daytime provider requests. Prospective collection
  is required for genuine out-of-sample promotion.
- Output: separate private aggregate audit artifact, with coverage and
  evidence availability, log loss/Brier and paired day-block intervals.
  Data completeness, useful model rankings and actual accuracy are unknown
  until the real validation executes.

No paid API, bankroll, lock, or Worker change.



## Validation hardening (audit_batch_v2)
- Score all legacy LR/RF/GB and equal ensemble, plain Elo and improved Elo against
  identical available events; include calibration bins with counts and coverage.
- Use the same one-hour forecast lead and score embargo for all training
  feature variants; compare the schedule fix separately with identical LR.
- Freeze all fitted model training labels at the retrospective holdout boundary;
  point-in-time team history may still update during holdout, as in live operation.
- Rank candidates only on a common development event cohort; require 90% coverage
  for individual eligibility/holdout comparison and at least 80% common
  development coverage. Sparse models stay research-only.
- Assessed new bounded RF/GB tuning configurations on earlier inner chronological
  splits, plus monotonic histogram boosting using Elo difference.
- The overnight artifact filename remains audit_batch_v1.json for workflow
  compatibility; its internal schema version is audit_batch_v2.
- Existing holdout is retrospective and reused, never promotion evidence.
- Remaining tests needing authentic data: multi-season coverage, timestamped
  prospective predictions, external sport metrics and all added candidate performance.
  Added Glicko-style uncertainty, inner-fold recency half-life selection, a
  margin-to-probability model with inner-fold residuals, difference-first LR,
  and isotonic calibration only when at least 1,000 earlier examples exist. No provider requests or live write.
