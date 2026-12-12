"""Read-only health gate for published OmniQuant artifacts."""
import json
import math
from datetime import datetime, timezone
from pathlib import Path

LEAGUES = {"NBA", "NFL", "NCAAB", "NCAAF", "NHL"}

def check(root=Path("public"), now=None, max_age_minutes=45):
    now = now or datetime.now(timezone.utc)
    errors = []
    for filename, stamp in (("sports.json", "updated_utc"), ("model_predictions.json", "generated_utc")):
        try:
            data = json.loads((root / filename).read_text())
            age = (now - datetime.fromisoformat(data[stamp].replace("Z", "+00:00"))).total_seconds()/60
            if not -2 <= age <= max_age_minutes:
                errors.append(f"{filename}: invalid freshness ({age:.1f} min)")
            if data.get("mode") != "TRACK_ONLY":
                errors.append(f"{filename}: unexpected mode")
            if filename == "sports.json":
                feeds = data["feeds"]
                for league in sorted(LEAGUES):
                    if feeds.get(league, {}).get("status") != "CONNECTED":
                        errors.append(f"{league}: disconnected")
                games = data["games"]
                if sum(feeds.get(l, {}).get("games", 0) for l in LEAGUES) != len(games):
                    errors.append("Feed counts do not match games")
            else:
                rows = data["predictions"]
                if data["prediction_count"] != len(rows):
                    errors.append("Prediction count mismatch")
                seen = set()
                for row in rows:
                    key = (row["sport"], str(row["event_id"]))
                    if key in seen or key[0] not in LEAGUES:
                        errors.append(f"Invalid or duplicate prediction: {key}")
                    seen.add(key)
                    p = row["home_probability"]
                    if not isinstance(p, (float, int)) or not math.isfinite(p) or not 0 <= p <= 1:
                        errors.append(f"Invalid probability: {key}")
                    if datetime.fromisoformat(row["prediction_utc"].replace("Z","+00:00")) >= datetime.fromisoformat(row["start_utc"].replace("Z","+00:00")):
                        errors.append(f"Late prediction: {key}")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(f"{filename}: {exc}")
    return errors

if __name__ == "__main__":
    errors = check()
    print(json.dumps({"status": "FAIL" if errors else "PASS", "errors": errors}, indent=2))
    raise SystemExit(bool(errors))
