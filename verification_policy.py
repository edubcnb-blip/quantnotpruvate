"""Release only existing daily credits; delayed schedules retain their unused allowance."""
import os
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York")
REPORT_HOURS = (12, 14, 17)
LIMITS={"props":(2,4,6),"totals":(2,5,8)}

def verification_limit(now, bucket):
    local=now.astimezone(ET)
    start=11 if bucket=="props" else 12
    if not start<=local.hour<23: return 0
    index=2 if local.hour>=17 else 1 if local.hour>=14 else 0
    return LIMITS[bucket][index]

def verification_epoch(now, bucket):
    """Beginning of the current allocation window, not a fabricated observation."""
    local=now.astimezone(ET)
    if not verification_limit(now,bucket): return None
    hour=17 if local.hour>=17 else 14 if local.hour>=14 else 11 if bucket=="props" else 12
    return local.replace(hour=hour,minute=0,second=0,microsecond=0)


def free_only_odds():
    """Explicit workflow context; never infer key validity from a free run."""
    return os.getenv("OMNIQUANT_ODDS_ACCESS") == "FREE_ONLY"
