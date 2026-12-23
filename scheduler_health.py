"""Read-only correlation of OmniQuant snapshot freshness and backend run history.

Only the fixed public backend workflow metadata may be fetched. No retries,
provider queries, workflow dispatch, state mutation, or forecast changes.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, HTTPRedirectHandler, build_opener

from agent_ops import stamp, SPECS, FRESH_MINUTES

URL = ("https://api.github.com/repos/edubcnb-blip/quantnotpruvate/"
       "actions/workflows/main.yml/runs?branch=main&per_page=30")
MAX_RESPONSE = 2 * 1024 * 1024
EXPECTED_INTERVAL_MINUTES = 15
GAP_MINUTES = 45
ACTIVE_LIMIT_MINUTES = 45
MAX_RUNS = 30
ACTIVE = {"queued", "in_progress", "requested", "waiting", "pending"}
EVENTS = {"schedule", "push", "workflow_dispatch"}
CONCLUSIONS = {"success", "failure", "cancelled", "timed_out", "action_required",
               "neutral", "skipped", "stale", "startup_failure"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_runs(token=None, *, opener=None):
    """One bounded GET. Never log URL query input, headers or raw responses."""
    heads = {"Accept": "application/vnd.github+json",
             "X-GitHub-Api-Version": "2022-11-28",
             "User-Agent": "omniquant-read-only-scheduler"}
    if token:
        heads["Authorization"] = "Bearer " + token
    try:
        request = Request(URL, headers=heads, method="GET")
        with (opener or build_opener(NoRedirect())).open(request, timeout=8) as response:
            raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            return None, "RESPONSE_TOO_LARGE", 1
        return json.loads(raw), None, 1
    except HTTPError as exc:
        return None, "HTTP_" + str(exc.code), 1
    except (OSError, URLError, TimeoutError, ValueError, RecursionError):
        return None, "METADATA_UNAVAILABLE", 1


def load_json(path):
    try:
        with Path(path).open("rb") as f:
            raw = f.read(MAX_RESPONSE + 1)
        return json.loads(raw) if len(raw) <= MAX_RESPONSE else None
    except (OSError, ValueError, RecursionError):
        return None


def minutes(now, then):
    return round((now - then).total_seconds() / 60, 2)


def sanitize_runs(payload, now):
    if not isinstance(payload, dict) or not isinstance(payload.get("workflow_runs"), list):
        return [], 0, False
    safe, invalid, seen = [], 0, set()
    for row in payload["workflow_runs"][:MAX_RUNS]:
        if not isinstance(row, dict):
            invalid += 1
            continue
        ident, event, status = row.get("id"), row.get("event"), row.get("status")
        created, updated = stamp(row.get("created_at")), stamp(row.get("updated_at"))
        started = stamp(row.get("run_started_at"))
        conclusion = row.get("conclusion")
        if (type(ident) is not int or ident <= 0 or ident in seen or
            row.get("head_branch") != "main" or not isinstance(event, str) or event not in EVENTS or
            not isinstance(status, str) or status not in ACTIVE | {"completed"} or
            created is None or updated is None or minutes(now, created) < -1 or
            updated < created or minutes(now, updated) < -1 or
            (started is not None and (started < created or started > updated)) or
            (status == "completed" and (not isinstance(conclusion, str) or conclusion not in CONCLUSIONS)) or
            (status != "completed" and conclusion is not None)):
            invalid += 1
            continue
        seen.add(ident)
        safe.append({"id": ident, "event": event, "status": status,
                     "conclusion": conclusion, "created_utc": created.isoformat(),
                     "updated_utc": updated.isoformat(),
                     "started_utc": started.isoformat() if started else None,
                     "created_age_minutes": minutes(now, created),
                     "updated_age_minutes": minutes(now, updated)})
    safe.sort(key=lambda r: (r["created_utc"],r["id"]), reverse=True)
    return safe, invalid, True


def snapshot_summary(payload, now):
    # The input may be a raw audit or a gateway supervisor report.
    if not isinstance(payload, dict):
        return {}
    audit = payload.get("audit", payload)
    if not isinstance(audit, dict) or not isinstance(audit.get("sources"), dict):
        return {}
    result = {}
    for name in SPECS:
        source = audit["sources"].get(name)
        if not isinstance(source, dict):
            continue
        ts = stamp(source.get("observed_utc"))
        if ts is None:
            result[name] = {"freshness": "UNKNOWN"}
            continue
        age = minutes(now, ts)
        freshness = "FUTURE" if age < -1 else "STALE" if age > FRESH_MINUTES else "FRESH"
        result[name] = {"freshness": freshness, "age_minutes": age,
                        "observed_utc": ts.isoformat()}
    return result


def diagnose(payload, audit_payload, now=None, *, scope="LOCAL_OR_UNKNOWN", error=None, calls=0):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("timezone required")
    now = now.astimezone(timezone.utc)
    rows, invalid, valid = sanitize_runs(payload, now)
    snapshots = snapshot_summary(audit_payload, now)
    flags = []
    stale = any(s["freshness"] == "STALE" for s in snapshots.values())
    unknown = len(snapshots) != len(SPECS) or any(s["freshness"] in {"UNKNOWN", "FUTURE"} for s in snapshots.values())
    if stale:
        flags.append("CHECKOUT_SNAPSHOT_STALE")
    if unknown:
        flags.append("SNAPSHOT_METADATA_INCOMPLETE")
    if not valid or error:
        flags.append("RUN_HISTORY_UNAVAILABLE")
    elif not rows:
        flags.append("NO_VALID_RUNS_IN_WINDOW")
    if invalid:
        flags.append("RUN_RECORDS_REJECTED")
    latest = rows[0] if rows else None
    scheduled = next((r for r in rows if r["event"] == "schedule"), None)
    successful = next((r for r in rows if r["conclusion"] == "success"), None)
    if scheduled:
        if scheduled["created_age_minutes"] > GAP_MINUTES and not invalid:
            flags.append("SCHEDULE_GAP")
    elif rows:
        flags.append("SCHEDULE_HISTORY_NOT_IN_WINDOW")
    if latest:
        if latest["status"] in ACTIVE:
            if latest["created_age_minutes"] > ACTIVE_LIMIT_MINUTES:
                flags.append("BACKEND_ACTIVE_OVER_LIMIT")
            else:
                flags.append("BACKEND_ACTIVE")
        elif latest["conclusion"] != "success":
            flags.append("LATEST_COMPLETED_RUN_NOT_SUCCESSFUL")
    if stale and successful and successful["updated_age_minutes"] <= GAP_MINUTES:
        # A checkout can predate the latest completed job. Never declare a
        # publication failure from this correlation alone, especially on a PR.
        flags.append("RECENT_SUCCESS_WITH_STALE_CHECKOUT")
    if stale and latest and latest["created_age_minutes"] > GAP_MINUTES and not invalid:
        flags.append("STALE_CHECKOUT_NO_RECENT_BACKEND_RUN")
    if not valid or error or not rows or unknown or invalid:
        status = "UNVERIFIED"
    elif any(f != "BACKEND_ACTIVE" for f in flags):
        status = "DEGRADED"
    else:
        status = "OK"
    actions = {
        "RUN_HISTORY_UNAVAILABLE": "Retry the read-only metadata check on the next authorized run; do not infer that the scheduler failed.",
        "NO_VALID_RUNS_IN_WINDOW": "Inspect workflow configuration and metadata availability.",
        "RUN_RECORDS_REJECTED": "Inspect rejected run metadata schema before interpreting the history.",
        "SCHEDULE_GAP": "Inspect GitHub Actions trigger history, workflow enabled state and scheduling delays; no backend dispatch is authorized.",
        "SCHEDULE_HISTORY_NOT_IN_WINDOW": "Inspect schedule-specific run history; a bounded page cannot prove a missing schedule.",
        "BACKEND_ACTIVE_OVER_LIMIT": "Review queued or running job and concurrency state without cancelling it.",
        "LATEST_COMPLETED_RUN_NOT_SUCCESSFUL": "Inspect the exact completed run's redacted failing step.",
        "RECENT_SUCCESS_WITH_STALE_CHECKOUT": "Compare the current main publication commit and snapshot timestamps with the successful run; checkout may predate its push.",
        "STALE_CHECKOUT_NO_RECENT_BACKEND_RUN": "Check scheduler cadence first; stale snapshots alone do not prove a feed outage.",
        "SNAPSHOT_METADATA_INCOMPLETE": "Validate snapshot timestamps and source availability.",
        "CHECKOUT_SNAPSHOT_STALE": "Keep stale data explicitly labeled; never retrospectively modify forecasts."
    }
    return {"mode": "READ_ONLY_SCHEDULER_DIAGNOSTIC", "status": status, "observed_utc": now.isoformat(),
            "snapshot_scope": scope, "expected_interval_minutes": EXPECTED_INTERVAL_MINUTES,
            "gap_threshold_minutes": GAP_MINUTES, "run_records_accepted": len(rows),
            "run_records_rejected": invalid, "metadata_error": error,
            "latest_run": latest, "latest_scheduled_run": scheduled, "latest_successful_run": successful,
            "snapshots": snapshots, "flags": flags,
            "next_checks": [{"code": f, "action": actions[f]} for f in flags if f in actions],
            "github_metadata_calls": calls, "provider_calls": 0, "paid_calls": 0,
            "llm_calls": 0, "repairs_applied": 0, "predictions_changed": 0}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--runs-json")
    source.add_argument("--github", action="store_true")
    parser.add_argument("--audit-json", required=True)
    parser.add_argument("--scope", choices=("LOCAL_OR_UNKNOWN", "PR_CHECKOUT", "MAIN_CHECKOUT"), default="LOCAL_OR_UNKNOWN")
    args=parser.parse_args(argv)
    if args.github:
        payload, error, calls=fetch_runs(os.environ.get("GITHUB_TOKEN"))
    else:
        payload, error, calls=load_json(args.runs_json), None, 0
    report=diagnose(payload, load_json(args.audit_json), scope=args.scope, error=error, calls=calls)
    print(json.dumps(report, ensure_ascii=True, separators=(",", ":"), allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
