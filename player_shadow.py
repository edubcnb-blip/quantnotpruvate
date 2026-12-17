"""Experimental NBA player stat projections, separate from market offers."""
from datetime import timedelta
from statistics import mean
import math
from prop_analytics import MARKETS, timestamp

def project(market, history, as_of):
    keys = MARKETS.get(market)
    if not keys:
        return None
    now = timestamp(as_of)
    if now is None: return None
    cutoff = now - timedelta(hours=24)
    samples = {}
    for row in history:
        try:
            day = timestamp(row["date"])
            values = [float(row[k]) for k in keys]
            minutes = float(row["minutes"])
            if (day is None or day > cutoff or row["completed"] is not True or not math.isfinite(minutes) or minutes <= 0
                    or not all(math.isfinite(v) and v >= 0 for v in values)):
                continue
            samples[str(row["event_id"])] = (day,sum(values),minutes)
        except (KeyError, ValueError, TypeError):
            continue
    ordered = sorted(samples.values(), reverse=True)
    if len(ordered) < 4:
        return None
    last4 = [v for _,v,_ in ordered[:4]]
    last14 = [v for d,v,_ in ordered if d >= now-timedelta(days=14)]
    last20 = [v for _,v,_ in ordered[:20]]
    long=ordered[:20]
    recent=ordered[:4]
    recent_minutes=mean(m for _,_,m in recent)
    long_minutes=mean(m for _,_,m in long)
    # Exposure-adjusted challenger: historical minutes only, not confirmed playing time.
    minutes_projection=.5*recent_minutes+.5*long_minutes
    rate=.5*sum(v for _,v,_ in recent)/sum(m for _,_,m in recent)+.5*sum(v for _,v,_ in long)/sum(m for _,_,m in long)
    return {"rolling_4":mean(last4),"rolling_14_days":mean(last14) if last14 else None,
            "shrunk_recent_mean":0.5*mean(last4)+0.5*mean(last20),
            "sample_4":len(last4),"sample_14":len(last14),"sample_20":len(last20),
            "historical_minutes_projection":minutes_projection, "stat_per_minute":rate,
            "minutes_adjusted_projection":minutes_projection*rate,
            "minutes_status":"HISTORICAL_HEURISTIC_NOT_CONFIRMED",
            "version":"player_minutes_v2", "calibrated":False, "status":"RESEARCH_ONLY"}
