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
