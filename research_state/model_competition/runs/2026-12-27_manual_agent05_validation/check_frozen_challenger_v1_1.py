#!/usr/bin/env python3
"""Read-only availability gate for frozen Challenger; the exit code is intentionally nonzero when missing evidence."""
import argparse
import hashlib
import json
import pathlib
import re
import sys
from datetime import datetime, timezone, timedelta

VERSION = "adaptive_v4_shadow_1"
SHA256 = re.compile(r"^[0-9a-f]{64}$")

def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None

def utc(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else None
    except (AttributeError, ValueError):
        return None

def valid_sha(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None

def compute_sha(path):
    h = hashlib.sha256()
    try:
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=pathlib.Path, default=pathlib.Path("v4_models/bundle.joblib"))
    parser.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path("v4_models/manifest.json"))
    parser.add_argument("--ledger", type=pathlib.Path, default=pathlib.Path("backend_state/v4_ledger.json"))
    parser.add_argument("--evidence", type=pathlib.Path, default=pathlib.Path("competition/challenger_report_v1.0.json"))
    parser.add_argument("--champion-sha", default="60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338")
    a = parser.parse_args()
    errors, warnings = [], []
    digest = compute_sha(a.bundle)
    manifest = read_json(a.manifest)
    ledger = read_json(a.ledger)
    evidence = read_json(a.evidence)
    if digest is None:
        errors.append("Frozen bundle missing/unreadable")
    metadata_ok = isinstance(manifest, dict) and manifest.get("version") == VERSION and valid_sha(manifest.get("sha256")) and manifest.get("sha256") == digest
    trained = utc(manifest.get("trained_utc")) if isinstance(manifest, dict) else None
    cutoff = utc(manifest.get("training_cutoff_utc")) if isinstance(manifest, dict) else None
    if not metadata_ok:
        errors.append("Immutable version/hash manifest missing or not matching bundle")
    if not trained or not cutoff or cutoff > trained:
        errors.append("Verified training cutoff and creation time unavailable")
    if not isinstance(ledger, list):
        errors.append("Original timestamped private ledger missing/unreadable")
        ledger = []
    pairs, unique = [], set()
    for row in ledger:
        if not isinstance(row, dict):
            continue
        if row.get("version") != VERSION or row.get("grade") != "GRADED" or row.get("status") != "PAIRED_SHADOW":
            continue
        cap, start, stamp, obs, schedule, grade, rowtrain = (utc(row.get(k)) for k in ("captured_utc","start_utc","champion_prediction_utc","champion_observed_utc","schedule_observed_utc","graded_utc","trained_utc"))
        p, q = row.get("champion"), row.get("adaptive")
        key = tuple(row.get(k) for k in ("sport","event_id","start_utc","home_id","away_id"))
        if not all(type(part) in (str, int) and part for part in key) or key in unique or not all((cap,start,stamp,obs,schedule,grade,rowtrain,trained,cutoff)):
            continue
        if not (metadata_ok and row.get("package_sha")==digest and digest and row.get("champion_sha")==a.champion_sha):
            continue
        if not (rowtrain==trained and cutoff<=trained<=cap and stamp<=obs<=cap and schedule<=cap and timedelta(hours=1)<=start-cap<=timedelta(hours=4) and grade>start):
            continue
        if not (type(p) in (int,float) and type(q) in (int,float) and 0<=p<=1 and 0<=q<=1 and type(row.get("actual")) is int and row.get("actual") in (0,1)):
            continue
        unique.add(key)
        pairs.append(row)
    if not pairs:
        errors.append("No preliminarily compatible paired ledger rows")
    if pairs:
        warnings.append("Preliminary ledger rows only: independent final identity, source availability, cutoff proof, odds, chronological risk settlement and protocol minimums still require Agent07 review")
    previous = prior_pairs = prior_report_consistent = None
    if isinstance(evidence, dict):
        backend = evidence.get("backend")
        shadow = backend.get("shadow") if isinstance(backend, dict) else None
        reported = shadow.get("sports") if isinstance(shadow, dict) else None
        metrics = evidence.get("metrics")
        if (isinstance(reported, dict) and reported and isinstance(metrics, dict)
                and all(isinstance(v, dict) and type(v.get("paired")) is int
                        and v["paired"] >= 0 for v in reported.values())):
            previous = evidence.get("strict_paired_games")
            prior_pairs = sum(v["paired"] for v in reported.values())
            prior_report_consistent = previous == prior_pairs == 0 and all(v is None for v in metrics.values())
        else:
            errors.append("Historical evidence invalid: expected backend/shadow/sports counts and metrics")
            pairs = []
    else:
        errors.append("Historical evidence missing/unreadable")
        pairs = []
    output = {"model":VERSION, "bundle":str(a.bundle), "bundle_sha256":digest, "manifest_hash_verified":metadata_ok, "ledger_rows":len(ledger),"preliminary_paired_rows":len(pairs),"historical_report_strict_pairs":previous,"historical_log_paired_count":prior_pairs,"prior_report_consistent":prior_report_consistent,"strict_score":None,"status":"BLOCKED" if errors else "PREREQUISITE_GATE_ONLY","errors":errors,"warnings":warnings,"network_calls":0,"model_changes":False}
    print(json.dumps(output, indent=2))
    return 2 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
