# OmniQuant PyTorch challenger
The CPU-only TORCH_MLP is an independent, uncalibrated team-win model evaluated alongside LR, RF, GB, ENSEMBLE and ADAPTIVE for NBA, NFL, NHL, NCAAB and NCAAF.

It reuses the existing chronological 36 pregame features and 24-hour event-start embargo, with training-only normalization, 80-game minimum, fixed seed, 32/16-unit hidden layers, binary cross-entropy, and bounded 30-epoch training. It does not request additional provider data.

The existing overnight job first saves its baseline report computation, then evaluates Torch on identical held-out games and writes overnight_state/torch-backtest.json into the existing research cache. The Torch step is isolated so dependency errors cannot invalidate baseline weights. No daytime model training, UI changes, market access, locked picks, private wallet state or baseline/adaptive model weights are changed. The Torch report explicitly shows missing sample coverage, matched Brier and accuracy. It is retrospective, not proof of live predictive performance.

Local or Colab:
```bash
pip install -r requirements.txt
pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0
python -m unittest -v test_torch_challenger test_shadow_research
python overnight_backtest.py --history backend_state/history.csv --torch --output overnight_state/torch-backtest.json
```

Promotion is a separate change: calibrate on strictly earlier data, track prospective forecasts, compare matched out-of-sample scores against existing ensemble, and review at 30/60/100/150+ observations per sport before assigning nonzero production weight. Player props, live totals and sequence models are future work, not implemented by this change.

The fixed 20% Torch / 80% adaptive candidate is evaluated on exactly the Torch-covered holdouts, with Brier delta and log loss. Its weight is experimental only and does not affect any live forecast.

Chronological probability calibration uses Platt scaling on at least 30 earlier out-of-fold outcomes, respecting the existing 24-hour embargo. A research-only gated blend compares 0%, 5%, 10% and 20% weights on at least 60 earlier calibrated outcomes, requiring at least .001 Brier improvement. Matched calibration-subset metrics exclude warm-up folds. Repeated evaluation on the original 28-day window is exploratory, not independent confirmation. Do not promote based on it.

Regularized challenger: a linear skip plus eight tanh units, dropout, AdamW, clipped standardized inputs, and early stopping on the last 20% of each training fold separated by 24 hours. Fit normalization only on inner training data, retain the best validation checkpoint and report its cutoff and epoch. Compare standalone and fixed 20% blend on same held-out events. Research only; current 28-day results are exploratory because prior results informed this architecture.

Prospective ledger: every overnight run uses the existing dated scoreboard snapshot (at most 12 hours old), pregame scheduled matches 1–48 hours away, and identical features for baseline, original Torch, regularized Torch, and fixed 20% blend. First predictions are immutable; only matching final events after the 24-hour embargo are graded. Report tracks 30/60/100/150 graded observations per sport. The independent GitHub Actions cache is refreshed each run; cache eviction can interrupt continuity, so the report flags whether the ledger was restored. No public picks, bankroll data or live weights are changed. A new sports sample is required to demonstrate generalization.

Coverage extension: nightly prospective tracking explicitly requests UTC dates spanning the next 48 hours from ESPN's existing scoreboard endpoints, up to 15 free schedule-only calls. Each event preserves the actual observation timestamp and source. A fresh dashboard snapshot is fallback only; dated non-pregame events supersede cached scheduled entries. No paid odds or market requests. Report records per-sport schedule health and request count.

Live display release: both original Torch and regularized Torch research forecasts are published as independent, clearly labelled secondary forecasts in the existing Predictions expandable cards. The fixed 20% challenger is diagnostic only and does not change production ensemble weights or existing locked picks. The allowlisted publication includes no bankroll, private markets, raw features or training audit. Separate results-only workflow at 1 AM and 3 AM Eastern reads confirmed finals from existing history cache without training or paid calls; the 24-hour training embargo remains unchanged. A missing ledger aborts grading rather than silently resetting records.
