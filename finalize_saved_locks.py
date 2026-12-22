"""Finalize only previously observed forecasts before expensive data collection."""
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from pick_locks import apply_locks
# Keep this operation independent of ML dependencies and data collection.
def summarize(results):
    def stats(rows):
        graded = [r for r in rows if r["result"] in ("CORRECT", "INCORRECT")]
        correct = sum(r["result"] == "CORRECT" for r in graded)
        return {"graded_count": len(graded), "correct": correct,
                "incorrect": len(graded)-correct,
                "pending": sum(r["result"] == "PENDING" for r in rows),
                "ties": sum(r["result"] == "TIE" for r in rows),
                "accuracy": correct/len(graded) if graded else None,
                "brier": sum(r["brier"] for r in graded)/len(graded) if graded else None}
    return {"overall": stats(results), "by_sport": {
        sport: stats([r for r in results if r["sport"] == sport])
        for sport in ("NBA", "NFL", "NHL", "NCAAB", "NCAAF")
    }}


path = Path("public/outcome_predictions.json")
if path.exists():
    prior = json.loads(path.read_text())
    current = deepcopy(prior)
    apply_locks(prior, current, datetime.now(timezone.utc), record_candidates=False)
    current["locked_performance"] = summarize(current["locked_results"])
    current["prediction_count"] = sum(r["status"] == "RESEARCH_FORECAST" for r in current["predictions"])
    if current != prior:
        current["locks_finalized_utc"] = datetime.now(timezone.utc).isoformat()
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(current, indent=2, allow_nan=False))
        tmp.replace(path)
