"""Credentialed odds calls are final verification only, after free evidence collection."""
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York")
REPORT_HOURS = (12, 14, 17)

def verification_limit(now, bucket):
    """Cumulative daily credits released across three report windows (ET, DST aware)."""
    local=now.astimezone(ET)
    limits={"props":(2,4,6),"totals":(2,5,8)}
    if bucket=="props" and 11<=local.hour<23:
        return 6 if local.hour>=17 else 4 if local.hour>=14 else 2
    return limits[bucket][REPORT_HOURS.index(local.hour)] if local.hour in REPORT_HOURS else 0
