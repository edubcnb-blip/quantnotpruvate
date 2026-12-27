# OmniQuant ML Lab v1

Separate TRACK_ONLY research track. No edits to Champion v1.6_raw, frozen
adaptive_v4_shadow_1, models.zip, production routing, locks, public data,
private ledger, wagers or provider access.

| Branch | Executable experiment |
| --- | --- |
| Supervised | L1 logistic, decision tree, KNN, Gaussian Naive Bayes; bounded multioutput Ridge score regression |
| Unsupervised | Training-only PCA, K-means, Isolation Forest and z-score diagnostics; compare augmented logistic probabilities |
| Semi-supervised | High-confidence self-training, compared with labelled-only model on same holdouts; intentionally masked older labels, NOT genuine partially labelled incoming feed |
| Reinforcement | Seeded epsilon-greedy bandit replay choosing a probability model per fold, negative Brier reward, embargoed feedback, no staking or market actions |

Run on existing cached history.csv only. Five supported sports, per-sport
weekly rolling folds and 24-hour event-start outcome embargo. Historical
features are retrospective, not contemporaneously recorded predictions.
At least 80 training games and both classes required per fold; ties excluded.
Coverage denominator is feature-eligible non-tied games, not all scheduled
games. Ridge estimates both scores; reports home/away/total MAE for same
decisive-game cohort; no segment or player prop claims.
No fill-in forecasts. Log loss, Brier, accuracy, calibration, paired
day-block intervals, matched coverage, cluster/outlier counts, label-mask
counts, selected arm and regression MAE are retained. Baseline is rebuilt
equal-weight LR/RF/GB, **not** archived production Champion; comparisons are
exploratory and cannot prove promotion eligibility. Current frozen Champion
vs Challenger competition remains independent. Real prospective tests
against exact Champion/Challenger hashes and source timestamps, distinct
validated prop/segment datasets and real unlabeled input contracts remain
required before expanding or promoting. No auto-promotion.

Nightly: separate read-only job in existing overnight workflow, actual
02:00–03:00 ET start guard (including manual dispatch), 12-minute timeout,
existing history cache read, aggregate artifact only, 30-day retention.
No new cron or data calls. Baseline overnight job remains independent.
PR CI tests synthetic fixtures only. Missing cache fails explicitly; a
no-scorable-games report is retained but exits nonzero.

Local synthetic tests:
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m unittest -v test_ml_lab

Within authorized overnight window:
    python ml_lab.py --history backend_state/history.csv --output ml_lab_state/report.json

Agent 05/06 continue independent frozen model evaluation. Agent 07 may
review the lab aggregate report beside existing model scorecards but must
not combine cohorts or label it a production Champion grade. Agent 08
verifies exact PR CI, scheduled artifact, and isolation before considering
a new versioned prospective research candidate.
