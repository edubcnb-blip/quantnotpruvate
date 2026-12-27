"""Independent untrained shadow benchmark; never a production model."""
import argparse
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

VERSION = "challenger_market_baseline_v1"
SPORTS = {"NBA", "NHL", "NFL", "NCAAB", "NCAAF"}

def timestamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def predict(row):
    if row["sport"] not in SPORTS or not row["event_id"] or not row["home_id"] or not row["away_id"] or row["home_id"] == row["away_id"] or not row["book"]:
        raise ValueError("invalid identity")
    if not timestamp(row["quote_utc"]) <= timestamp(row["decision_utc"]) < timestamp(row["start_utc"]):
        raise ValueError("non-pregame quote")
    h, a = float(row["home_decimal"]), float(row["away_decimal"])
    if not all(math.isfinite(x) and x > 1 for x in (h, a)):
        raise ValueError("invalid price")
    return (1/h)/(1/h+1/a)

def replay(rows):
    seen = set()
    losses, briers, hits = [], [], []
    for row in rows:
        key = (row["sport"], row["event_id"])
        if key in seen:
            raise ValueError("duplicate event")
        seen.add(key)
        p = predict(row)
        if row["final_home_id"] != row["home_id"] or row["final_away_id"] != row["away_id"] or timestamp(row["final_utc"]) <= timestamp(row["start_utc"]):
            raise ValueError("invalid final identity or time")
        y = row["home_win"]
        if type(y) is not int or y not in (0, 1):
            raise ValueError("invalid final outcome")
        losses.append(-math.log(p if y else 1-p))
        briers.append((p-y)**2)
        hits.append(int((p >= .5) == bool(y)))
    n = len(hits)
    return {"n": n, "accuracy": sum(hits)/n if n else None, "brier": sum(briers)/n if n else None, "log_loss": sum(losses)/n if n else None}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    print(json.dumps({"version": VERSION, "training_cutoff": None, "training_status": "UNTRAINED", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "input_sha256": hashlib.sha256(raw).hexdigest(), "metrics": replay(json.loads(raw)), "promotion_eligible": False}, indent=2))

if __name__ == "__main__":
    main()
