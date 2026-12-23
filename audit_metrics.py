"""Matched-event probability diagnostics for offline research only."""
import numpy as np
import pandas as pd

EPS = 1e-7


def log_losses(y, p):
    y = np.asarray(y, dtype=float)
    p = np.clip(np.asarray(p, dtype=float), EPS, 1-EPS)
    return -(y*np.log(p)+(1-y)*np.log1p(-p))


def metrics(rows, model):
    if not rows:
        return dict(samples=0, brier=None, log_loss=None, accuracy=None, no_call=0)
    y = np.asarray([r["actual"] for r in rows])
    p = np.asarray([r[model] for r in rows])
    picks = p != .5
    return dict(samples=len(rows), brier=float(np.mean((p-y)**2)),
                log_loss=float(np.mean(log_losses(y,p))),
                accuracy=float(np.mean((p[picks]>.5)==y[picks])) if picks.any() else None,
                no_call=int((~picks).sum()))


def paired_interval(rows, baseline, challenger, *, draws=2000, seed=42):
    """Resample whole UTC game days; negative loss difference favors challenger.

    Descriptive intervals, not an automatic promotion test. Shared teams and
    multiple comparisons can create additional dependence.
    """
    if not rows:
        return dict(samples=0, days=0, delta=None, ci95=None)
    y = [r["actual"] for r in rows]
    d = log_losses(y,[r[challenger] for r in rows])-log_losses(y,[r[baseline] for r in rows])
    days = np.asarray([pd.Timestamp(r["date"]).floor("D") for r in rows])
    blocks = [d[days==day] for day in np.unique(days)]
    result = dict(samples=len(rows), days=len(blocks), delta=float(d.mean()), ci95=None)
    if len(blocks) < 10:
        return result
    rng = np.random.default_rng(seed)
    sums = np.asarray([b.sum() for b in blocks])
    sizes = np.asarray([len(b) for b in blocks])
    indices = rng.integers(0,len(blocks),size=(draws,len(blocks)))
    values = sums[indices].sum(axis=1)/sizes[indices].sum(axis=1)
    result["ci95"] = np.percentile(values,[2.5,97.5]).tolist()
    return result



def calibration(rows, model, bins=10):
    """Reliability diagram data; empty bins stay absent, counts remain visible."""
    if not rows:
        return []
    y = np.asarray([r["actual"] for r in rows], dtype=float)
    p = np.asarray([r[model] for r in rows], dtype=float)
    if not np.all(np.isfinite(p) & (p >= 0) & (p <= 1)):
        raise ValueError("Calibration requires finite probabilities in [0, 1]")
    bucket = np.minimum((p*bins).astype(int), bins-1)
    return [dict(lower=i/bins, upper=(i+1)/bins, samples=int((bucket==i).sum()),
                 mean_probability=float(p[bucket==i].mean()),
                 observed_home_win_rate=float(y[bucket==i].mean()))
            for i in range(bins) if (bucket==i).any()]
