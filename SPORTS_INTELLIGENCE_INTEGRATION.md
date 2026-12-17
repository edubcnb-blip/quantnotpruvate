# OmniQuant: prediction-first integration (TRACK_ONLY)

## Comparison and decisions
The supplied master prompt describes a research protocol rather than trained models.
OmniQuant already has LR, RF, GB, equal/adaptive ensemble, 24-hour chronological
embargo, separate game/segment totals, NBA player history, regulation pace,
and the offline 2:15 a.m. Eastern walk-forward job. Preserve these and NCAA
coverage. Do not alter SEC engine, bankroll visibility, public rate limits,
or private money-mode policy.

## Implemented challenger
- Score-only Elo baseline with opponent strength and sample shrinkage, compared
  to existing LR/RF/GB and adaptive ensemble. No provider requests.
- Evidence: recent four vs overall, venue splits, opponent rating, sample size,
  rest since last eligible recorded start (not medical fatigue or confirmed rest).
- Exact match/start/team pregame data check with expiry and missing evidence.
  A source reporting injury groups is not proof a lineup is confirmed.
- First real pregame record per sport/event/model/revision; grade only observed
  matching finals. Void mismatched schedule/identity rather than rewrite forecasts.
- Brier score, accuracy, reliability bins, empirical bin estimates only after
  100 prior graded observations and 30 in-bin. These are diagnostic estimates,
  not validated calibration. Insufficient data = no confidence claim.
- Compare model direction and spread without promoting an untested learner.
  Existing offline overnight job also compares Elo with all five model outputs
  on the exact same held-out matches; weight tuning is unchanged.
  All confidence tiers currently PASS pending real validation and adequate
  data. A high raw probability does not establish expected value.
- Immutable record persisted outside public assets in research_state/;
  publish only current research and aggregate performance in existing outcome
  response. No new dashboard request. Preserve the last successful snapshot
  when new research fails; timestamp exposes staleness.
- NBA historical minutes and per-minute stat projection challenger, with
  exposure shrinkage. Not a verified lineup, usage rate or wager probability.
- Fréchet bounds helper for 2-3 binary outcomes, not an independence claim or a
  recommendation. Actual joint probability unavailable without dependence data.
- Pre-price-comparison research inside the backend. Existing raw data
  collection can fetch market offers first, but models use only scores and
  explicitly allowlisted non-price evidence. No EV or money mode activated.

## Open items / required evidence
- Confirmed lineups and injury effects, travel, weather, coaching/game script,
  player opportunities/usage and incentives, former-team context, career milestones:
  require timestamped sources and measurement of incremental predictive value.
  Do not turn narratives into arbitrary boosts. Missing data remains unverified.
- Validate confidence tiers separately by sport/market with chronological
  holdout and calibration; compare against 0.5 and home-rate baselines.
  Do not claim accuracy based on synthetic test fixtures.
- MLB and soccer feeds: add separate adapters, season/weather/pitcher/lineup
  features, draw-capable three-way soccer models, settlement contracts and tests
  before showing coverage. Never map a soccer draw to away loss.
- NHL/NFL athlete-level opportunity data and complete props outcome ledgers.
  NBA minute model intentionally uses existing data; no new API purchases.
- Distributional totals models (Poisson/negative binomial for suitable count
  data; validated simulation for other sports) should be compared to the
  existing score model; not applied universally without variance tests.
- Calibrate dependence and verify settlement/void rules before any combined
  probability or price comparison. Keep paper and any explicit real-money
  ledgers separate; no stakes or bankroll in the public project.
- Offline overnight review: inspect calibration, source misses, model
  disagreement and losses without post hoc causal stories. Never refit solely
  because of one loss. No new daytime ChatGPT automation work.

## Verification
Unit tests use synthetic fixtures for logic and the repository's existing
model archive for compatibility. Browser regression fixtures exercise lazy
expandable research panels and the existing public worker route allowlist.
Release requires successful CI and a verified fresh public snapshot.


## Pregame evidence coverage follow-up
- Scoreboard observations use their actual response timestamp and verify both
  team IDs, exact event ID, scheduled start and explicit pregame status.
- Separate SCHEDULE_ONLY from PARTIAL (matched injury report field) and
  UNAVAILABLE. A verified schedule or empty injury list does not establish a
  confirmed lineup, healthy athlete or calibrated confidence.
- Reuse verified ESPN summary responses already collected by the sports engine.
  For imminent games within four hours, use up to eight additional public
  event summaries per backend run, with one-hour freshness cache, bounded
  timeouts and immediate stop on 401/403/429. No Odds API requests added.
- Show provider-reported individual injury statuses only when linked to a
  verified athlete and participating team. Never infer unreported availability.
- Compute scheduled start-to-start gaps from actual completed-game starts and
  separately identified intervening scheduled games. The gap is not medical
  recovery, travel distance or guaranteed rest; it does not change model weights.
- Align NCAA football historical scoreboard scope with the existing collector.
- Still pending: independently verified starting lineups, player usage, travel,
  coaching, weather, milestones, and evidence-based incremental model gains.

## Independent player-history research
- Collect existing completed NBA, NFL and NHL box scores only after matching
  ESPN event ID, both team IDs, observed start time and explicit final status.
- Exact athlete IDs and participating teams; DNP/inactive, ambiguous and
  mismatched or missing statistics are not treated as zero. Negative NFL yards
  are valid observations.
- Research forecasts use observed recent and longer sample shrinkage, with
  optional historical NBA minutes, NHL time on ice, NFL pass attempts, carries
  and targets. Minimum four observed games, conservative 24-hour embargo and
  freshness checks; comparisons are conditional upon unverified participation.
- First pregame projection is immutable; grade only matching completed stat,
  and report mean absolute error versus the recency-only baseline, separated by
  sport and stat. No wager line or probability fabricated.
- Cache-backed SQLite storage under backend_state. The GitHub cache may be
  evicted; this is not yet a permanent backup. Only current bounded projections
  and aggregate research metrics are exposed through the existing sports feed.
- No additional provider calls for this phase. Coverage warms as actual game
  observations arrive; bounded historical backfill and verified current teams
  are subsequent work. No automated player-prop recommendations or money mode.

## Daily reports and free-first market verification (Dec 17)

- Target report times: noon, 14:00, 17:00 America/New_York, including weekends
  and both DST offsets. Backend scheduled at 15-minute intervals; capture the first
  fresh completed run within the target hour. Hosted job queues can delay publication.
- Store each same-day, still-upcoming matchup with exact identity, forecast timestamp,
  archive and challenger winners, model disagreement, full/segment totals, free-evidence
  status and eligible pro-player research. Report raw estimates and PASS, not bet advice.
- Earlier reports are immutable. Compare winner changes against the previous available
  slot and preserve records by date in research_state/daily_reports. Never reconstruct
  a missed time from later evidence. Current day's report is available on Daily Report.
- Public no-key sources checked first: ESPN league scoreboards, matched summaries,
  observed final team/player box scores, NBA official scoreboard and injury index,
  NHL official scoreboard, nflverse schedule, NCAA community basketball scoreboard.
  Official NBA PDF parsing and independent NCAA football schedule matching are still
  open. A reachable injury index is not a confirmed injury report. A matching schedule
  is not confirmation of a lineup. Record source failures and stale/missing rows.
- Credentialed odds requests use only the report hours once no-key evidence has run.
  Existing credit caps are unchanged (6 props and 8 totals per UTC day); release them
  cumulatively at the three Eastern slots (2/4/6 props and 2/5/8 totals). Keep valid
  cached quotes after hours, never present a cached quote as a confirmed active line.
  Prefer explicit free scoreboard totals and request only missing segments; no quota
  increase. Provider availability, API service and scheduled run timing are not guaranteed.
- Follow-up: parse timestamped official injury PDFs; test official/authorized sources
  for all five leagues, including NCAA football, add availability/freshness checks
  and daily NCAA hidden-gem research, compare immutable report outcomes with finals.
