"""Publish allowlisted public research fields, never training or bankroll state."""
import json
from pathlib import Path
import pandas as pd
from torch_prospective import MODELS, summarize, atomic_json, VERSION


def public_snapshot(ledger, now):
    now=pd.Timestamp(now).tz_convert("UTC")
    rows=[]
    for r in ledger:
        if r["version"] != VERSION or set(r["probabilities"]) != set(MODELS):
            raise ValueError("Invalid prospective record")
        start=pd.Timestamp(r["start_utc"])
        stamp=pd.Timestamp(r["prediction_utc"])
        if not stamp<start or stamp>now or start<now-pd.Timedelta(days=7):
            continue
        probs={k:float(r["probabilities"][k]) for k in MODELS}
        if not all(0<=x<=1 for x in probs.values()):
            raise ValueError("Invalid probability")
        # Team identity is public sports metadata; never expose private ledger data.
        if not r.get("home_id") or not r.get("away_id") or str(r["home_id"])==str(r["away_id"]):
            continue
        row={k:r[k] for k in ("sport","event_id","start_utc","prediction_utc","status")}
        row.update(home_id=str(r["home_id"]),away_id=str(r["away_id"]))
        row["probabilities"]=probs
        rows.append(row)
    return dict(scope="TORCH_PROSPECTIVE_RESEARCH",mode="TRACK_ONLY",
                generated_utc=now.isoformat(),predictions=rows,performance=summarize(ledger))


if __name__=="__main__":
    path=Path("torch_prospective_state/ledger.json")
    if not path.exists():
        raise SystemExit("No restored prospective ledger; retain prior public snapshot")
    ledger=json.loads(path.read_text())
    atomic_json(Path("public/torch_predictions.json"),public_snapshot(ledger,pd.Timestamp.now(tz="UTC")))
