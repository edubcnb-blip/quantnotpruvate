"""Finalize only previously observed forecasts before expensive data collection."""
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from pick_locks import apply_locks
from outcome_engine import summarize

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
