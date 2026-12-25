"""Persist only already-public sports research. No network calls, training, or secrets.

Per-run receipts record capture (not public delivery) time, actual immutable
forecast/price/lock/result rows, and SHA-256 of the exact source documents.
The backend commits both files and independently checks their remote bytes.
"""
import argparse
import gzip
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
MAX_AGE = timedelta(minutes=45)
SOURCES = {
    "outcomes": ("outcome_predictions.json", "generated_utc", "predictions"),
    "totals": ("model_predictions.json", "generated_utc", "predictions"),
    "reports": ("daily_reports.json", "generated_utc", "reports"),
    "sports": ("sports.json", "updated_utc", "games"),
    "history": ("historical_results.json", "generated_utc", "games"),
    "expanded": ("expanded_stats.json", "generated_utc", "games"),
}
# Restrict sports archive to research and event/score fields already public.
SPORT_FIELDS = ("sport", "id", "event_id", "start", "start_utc", "status",
                "teams", "total_markets", "moneyline_quotes", "player_props", "player_history_research",
                "independent_schedule_check", "live_pace")
SPORT_TOP = ("updated_utc", "mode", "feeds", "free_source_health", "player_props_health")
TOP_FIELDS = {
    "outcomes": ("generated_utc", "mode", "scope", "model_version", "model_sha256",
                 "model_source_latest_utc", "calibrated",
                 "predictions", "results", "pick_ledger", "locked_results",
                 "performance", "locked_performance", "locks_finalized_utc"),
    "totals": ("generated_utc", "mode", "model_version", "predictions",
               "total_results", "full_game_results", "feed_health", "total_market_health"),
    "reports": ("generated_utc", "date", "timezone", "mode", "reports"),
    "history": ("generated_utc", "updated_utc", "mode", "games", "segments"),
    "expanded": ("generated_utc", "mode", "games"),
}

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()

def select(row, fields):
    return {k:row[k] for k in fields if k in row}

def time_value(value):
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return stamp if stamp.tzinfo is not None else None
    except (ValueError, TypeError):
        return None

def write_once(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as output:
            output.write(raw)
    except FileExistsError:
        if path.read_bytes() != raw:
            raise ValueError("Cannot replace immutable run evidence: "+str(path))

def publish(root, run_id, attempt, source_commit, now=None):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None or not str(run_id).isdigit() or not str(attempt).isdigit():
        raise ValueError("Invalid run identity or time")
    if len(source_commit)!=40 or any(c not in "0123456789abcdef" for c in source_commit):
        raise ValueError("Invalid Git source commit")
    root = Path(root)
    day = now.astimezone(ET).date().isoformat()
    stem = str(run_id)+"."+str(attempt)
    directory = root/"research_state"/"backend_runs"/day
    snapshot = directory/(stem+".json.gz")
    receipt = directory/(stem+".json")
    # Never overwrite a previous observation or silently substitute current data.
    if receipt.exists() or snapshot.exists():
        raise ValueError("Run identity already has evidence; use actual next run attempt")
    meta, records = {}, {}
    for name, (filename, timestamp, array) in SOURCES.items():
        try:
            raw = (root/"public"/filename).read_bytes()
            data = json.loads(raw)
            if not isinstance(data,dict) or not isinstance(data.get(array),list) or not all(isinstance(x,dict) for x in data[array]):
                raise ValueError("Invalid rows")
            if data.get("mode") != "TRACK_ONLY":
                raise ValueError("Invalid public mode")
            t = time_value(data.get(timestamp))
            if name == "history" and not t:
                t = time_value(data.get("updated_utc"))
            age = now-t if t else None
            status = ("UNKNOWN_TIMESTAMP" if age is None else "FUTURE" if age < timedelta(0)
                      else "STALE" if age > MAX_AGE else "FRESH")
            meta[name] = {"source":filename,"source_sha256":digest(raw),
                          "source_timestamp":t.isoformat() if t else None,
                          "row_count":len(data[array]),"status":status}
            if name == "sports":
                records[name] = {**select(data, SPORT_TOP), "games":[select(r, SPORT_FIELDS) for r in data[array]]}
            else:
                records[name] = select(data, TOP_FIELDS[name])
        except (OSError, ValueError, TypeError) as exc:
            # Class names only; raw errors may contain data/provider details.
            meta[name] = {"source":filename,"status":"UNAVAILABLE","error_type":type(exc).__name__}
    snapshot_bytes = gzip.compress(encode(records), compresslevel=6, mtime=0)
    relative = str(snapshot.relative_to(root))
    health = "RECORDED" if all(meta[name]["status"]=="FRESH" for name in ("sports","outcomes","totals","reports")) else "PARTIAL_DATA"
    totals = records.get("totals",{}).get("predictions",[])
    sports_games = records.get("sports",{}).get("games",[])
    coverage = {
        "winner_forecasts":sum(r.get("status")=="RESEARCH_FORECAST" for r in records.get("outcomes",{}).get("predictions",[])),
        "total_rows":len(totals),
        "total_rows_with_decimal_price":sum(type(r.get("decimal_odds")) in (int,float) and r["decimal_odds"]>1 for r in totals),
        "moneyline_quote_pairs":sum(len(r.get("moneyline_quotes") or []) for r in sports_games if isinstance(r.get("moneyline_quotes"),list)),
        "player_offer_rows":sum(len(r.get("player_props") or []) for r in sports_games if isinstance(r.get("player_props"),list)),
    }
    receipt_data = {"schema_version":1, "mode":"TRACK_ONLY", "scope":"PUBLIC_RESEARCH_ONLY",
                    "run_id":str(run_id), "attempt":str(attempt), "source_commit":source_commit,
                    "captured_utc":now.isoformat(), "eastern_date":day, "status":health,
                    "publication_status":"UNVERIFIED_AT_CAPTURE", "sources":meta, "coverage":coverage,
                    "snapshot_path":relative, "snapshot_sha256":digest(snapshot_bytes),
                    "report_slots":[select(r,("slot","status","captured_utc","scheduled_utc","missed_observed_utc")) for r in records.get("reports",{}).get("reports",[])]}
    write_once(snapshot,snapshot_bytes)
    write_once(receipt,encode(receipt_data))
    verify(root,receipt)
    return receipt.relative_to(root)

def verify(root, receipt):
    root=Path(root)
    record=json.loads(Path(receipt).read_bytes())
    snapshot=root/record["snapshot_path"]
    if snapshot.resolve().parent != Path(receipt).resolve().parent:
        raise ValueError("Snapshot path outside receipt directory")
    raw=snapshot.read_bytes()
    if digest(raw)!=record["snapshot_sha256"]:
        raise ValueError("Snapshot digest mismatch")
    data=json.loads(gzip.decompress(raw))
    if not isinstance(data,dict):
        raise ValueError("Invalid archived snapshot")
    return record

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default=".")
    parser.add_argument("--run-id",default=os.environ.get("GITHUB_RUN_ID"))
    parser.add_argument("--attempt",default=os.environ.get("GITHUB_RUN_ATTEMPT"))
    parser.add_argument("--source-commit",default=os.environ.get("GITHUB_SHA"))
    parser.add_argument("--verify",help="Verify previously written receipt")
    args=parser.parse_args()
    if args.verify:
        print(verify(args.root,args.verify)["status"])
    else:
        print(publish(args.root,args.run_id,args.attempt,args.source_commit))
