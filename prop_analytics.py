"""Descriptive NBA prop research; no unvalidated probabilities or picks."""
from datetime import datetime
from statistics import mean, stdev
import math

MARKETS = {
    "player_points": ("points",),
    "player_rebounds": ("rebounds",),
    "player_assists": ("assists",),
    "player_threes": ("threes",),
    "player_points_rebounds_assists": ("points","rebounds","assists"),
    "player_steals": ("steals",),
    "player_blocks": ("blocks",),
}

def timestamp(value):
    d = datetime.fromisoformat(value.replace("Z","+00:00"))
    if d.tzinfo is None:
        raise ValueError("Timezone required")
    return d

def analyze(offer, history, cutoff, opponent_id=None):
    """History must contain verified player ID, event ID, date, minutes and stats.
    Caller must supply only records for the same verified athlete.
    """
    keys = MARKETS.get(offer.get("market"))
    line = offer.get("line")
    side = str(offer.get("side","")).lower()
    if not keys or side not in ("over","under") or not isinstance(line,(int,float)) or not math.isfinite(line):
        return {"status":"UNSUPPORTED_MARKET"}
    before = timestamp(cutoff)
    rows = {}
    for row in history:
        try:
            if timestamp(row["date"]) >= before or not row.get("event_id") or not row.get("completed"):
                continue
            minutes = float(row["minutes"])
            values = [float(row[k]) for k in keys]
            if minutes <= 0 or not all(math.isfinite(v) and v >= 0 for v in values+[minutes]):
                continue
            rows[row["event_id"]] = (timestamp(row["date"]),sum(values),minutes,row.get("opponent_id"),row.get("venue"))
        except (ValueError,TypeError,KeyError,OverflowError):
            continue
    ordered = sorted(rows.values(),reverse=True,key=lambda r:r[0])
    def summarize(sample):
        vals = [r[1] for r in sample]
        wins = sum(v>line if side=="over" else v<line for v in vals)
        pushes = sum(v==line for v in vals)
        losses = len(vals)-wins-pushes
        return {"games":len(vals),"average":mean(vals) if vals else None,
                "average_minutes":mean(r[2] for r in sample) if sample else None,
                "stddev":stdev(vals) if len(vals)>1 else None,
                "hits":wins,"misses":losses,"pushes":pushes,
                "historical_hit_rate":wins/(wins+losses) if wins+losses else None}
    return {"status":"DESCRIPTIVE_ONLY" if len(ordered)>=10 else "INSUFFICIENT_HISTORY",
            "last_5":summarize(ordered[:5]),"last_10":summarize(ordered[:10]),
            "last_20":summarize(ordered[:20]),
            "opponent_history":summarize([r for r in ordered if opponent_id is not None and r[3]==opponent_id]),
            "home":summarize([r for r in ordered if r[4]=="home"]),
            "away":summarize([r for r in ordered if r[4]=="away"]),
            "projection":None,"model_probability":None,"expected_value":None}
