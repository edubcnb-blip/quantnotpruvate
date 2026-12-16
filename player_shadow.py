"""Experimental NBA player stat projections, separate from market offers."""
from datetime import timedelta
from statistics import mean
import math
from prop_analytics import MARKETS, timestamp

def project(market, history, as_of):
    keys = MARKETS.get(market)
    if not keys:
        return None
    cutoff = timestamp(as_of) - timedelta(hours=24)
    samples = {}
    for row in history:
        try:
            day = timestamp(row["date"])
            values = [float(row[k]) for k in keys]
            if (day > cutoff or not row["completed"] or float(row["minutes"]) <= 0
                    or not all(math.isfinite(v) and v >= 0 for v in values)):
                continue
            samples[row["event_id"]] = (day,sum(values))
        except (KeyError, ValueError, TypeError):
            continue
    ordered = sorted(samples.values(), reverse=True)
    if len(ordered) < 4:
        return None
    last4 = [v for _,v in ordered[:4]]
    last14 = [v for d,v in ordered if d >= timestamp(as_of)-timedelta(days=14)]
    last20 = [v for _,v in ordered[:20]]
    return {"rolling_4":mean(last4),"rolling_14_days":mean(last14) if last14 else None,
            "shrunk_recent_mean":0.5*mean(last4)+0.5*mean(last20),
            "sample_4":len(last4),"sample_14":len(last14),"sample_20":len(last20),
            "calibrated":False, "status":"RESEARCH_ONLY"}
