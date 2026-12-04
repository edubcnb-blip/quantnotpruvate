import json
from datetime import datetime, timezone
from pathlib import Path
from paper_engine import PaperLedger

def publish():
    state = Path("backend_state")
    state.mkdir(exist_ok=True)
    ledger = PaperLedger(str(state / "paper.sqlite3"))
    try:
        summary = ledger.summary()
        summary["updated_utc"] = datetime.now(timezone.utc).isoformat()
        target = Path("public/paper_summary.json")
        target.parent.mkdir(exist_ok=True)
        temporary = target.with_suffix(".tmp")
        temporary.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        temporary.replace(target)
    finally:
        ledger.db.close()

if __name__ == "__main__":
    publish()
