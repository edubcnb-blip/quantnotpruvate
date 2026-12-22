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
