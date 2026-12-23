# OmniQuant Adaptive Intelligence v4 (reviewed cutover) 

Current archived team-outcome predictions remain the champion. No totals,
player props, public dashboard forecasts, prediction locks, bankroll or
private market routes are replaced by default. The system does not place bets.

- Nightly within 00:00–04:00 Eastern (retry schedule): read existing cached historical scores and archive;
  fit per-sport LR, GB, histogram boosting, tuned RF/GB, recency LR,
  margin model and optional regularized Torch (portable NumPy inference).
  Elo and Glicko-style ratings are computed chronologically. No provider calls.
- The existing backend restores the overnight bundle and archive; captures
  actual verified pregame comparisons at the first eligible observation
  between four hours and one hour before game start. Both probabilities,
  champion source hash and challenger bundle hash, timestamp, identity and
  components are recorded without modifying the champion.
- A stale or missing bundle, insufficient training or invalid inference
  is explicitly unavailable. A verified champion opportunity still enters
  the denominator. Models and ledgers live in the backend cache, not public files.
- Later confirmed finals are identity- and start-aligned; ties and unverifiable
  events are excluded. Forecasts are immutable, grades can reflect official corrections.
- Equal weights and shrunk inverse-Brier adaptive weights are recorded separately;
  only previous observed grades (with a result embargo) may influence weights.
  Platt calibration is a separate candidate after 200 earlier matched examples.
- The adaptive candidate is preregistered. Compare the first chronological
  qualifying cohort with the same champion hash and component set: at least
  200 graded games, 20 UTC game days, 90% coverage among captured verified
  champion opportunities, paired day-block 95% log-loss interval below zero,
  and no Brier degradation. Later corrections may update grades; the gate
  is an eligibility report, **not** an automatic production switch. Calibration
  is reported separately, not presumed beneficial.
- Cache restore missing, model unavailable or scoring errors must not affect
  public forecast generation. The previous incumbent remains until prospective
  evidence and a separate tested, reversible deployment approve a replacement.
- Model bundles are generated only on the trusted main nightly workflow;
  pull requests test locally on temporary artifacts and never publish them.
- Historical final starts remain retrospective schedule proxies. Genuine
  timestamped prospective evidence is the necessary next validation step.

State: backend_state/v4_ledger.json and backend_state/v4_scorecard.json.
Bundle: v4_models/bundle.joblib. Both are private operational cache paths;
only redacted aggregate metrics are logged by backend runs.

## Reviewed production routing (disabled by default)

Only a separately reviewed and merged `v4_promotion.json` may activate routing.
Its schema is `{"version":"adaptive_v4_shadow_1","approved":[{"sport":"NBA","champion_sha":"<verified incumbent hash>","model_set":"<exact eligible cohort>","reviewed_utc":"<actual UTC review timestamp>"}]}`. This is illustrative, not an approval. Do not add a file until independently reviewed prospective evidence passes the gate. The runtime independently rechecks the archived graded cohort, exact hashes/component set, fresh model bundle, official event identity and four-to-one-hour window; it falls back to the archived model otherwise. Removing the approval file rolls back routing for future unlocked games. Already confirmed picks are immutable. The shadow comparison keeps the incumbent independent after cutover, and totals, props, private data and TRACK_ONLY remain unchanged. Model probability remains raw and uncalibrated.
