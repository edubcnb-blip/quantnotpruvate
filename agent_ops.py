"""Offline, read-only OmniQuant operations agent. Python 3.11+, standard library.
Never calls providers, an LLM, or a prediction model; never rewrites a snapshot.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
import time

from pick_locks import EARLY_SEAL_MINUTES, MAX_SEAL_CANDIDATE_AGE, eligible

VERSION = "1.0.0"
SPORTS = frozenset({"NBA", "NFL", "NHL", "NCAAB", "NCAAF"})
SPECS = {
    "sports": ("sports.json", "updated_utc", "games"),
    "outcomes": ("outcome_predictions.json", "generated_utc", "predictions"),
    "totals": ("model_predictions.json", "generated_utc", "predictions"),
}
MAX_BYTES = 32 * 1024 * 1024
MAX_ATTEMPTS = 2
FRESH_MINUTES = 30
PROMPT = ("You are the OmniQuant operations reviewer. Use only the supplied "
          "telemetry. Separate verified facts from unknowns. Never generate picks, "
          "change forecasts or locks, spend provider credits, or execute commands. "
          "Report the issue, evidence, and next safe verification step. "
          "Uncalibrated forecasts are research only.")


def stamp(value):
    if not isinstance(value, str):
        return None
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result.astimezone(timezone.utc) if result.tzinfo else None
    except ValueError:
        return None


def mapping(value):
    return value if isinstance(value, dict) else {}


def text_id(value):
    return str(value) if isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).strip() else None


def numeric(value):
    try:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    except OverflowError:
        return False


def identity(row, sports=False):
    row = mapping(row)
    sport = row.get("sport")
    eid = text_id(row.get("id" if sports else "event_id"))
    start = stamp(row.get("start" if sports else "start_utc"))
    if not isinstance(sport, str) or sport not in SPORTS or eid is None or start is None:
        return None
    return sport, eid, start


def sides(row, sports=False):
    if sports:
        teams = mapping(row.get("teams"))
        a, b = mapping(teams.get("home")), mapping(teams.get("away"))
        home, away = a.get("name"), b.get("name")
        ids = text_id(a.get("id")), text_id(b.get("id"))
    else:
        home, away = row.get("home"), row.get("away")
        ids = text_id(row.get("home_id")), text_id(row.get("away_id"))
    if not all(isinstance(t, str) and t.strip() for t in (home, away)) or home == away:
        return None
    if ids[0] and ids[0] == ids[1]:
        return None
    return (home, away, *ids)


def scheduled_placeholder(row):
    row=mapping(row)
    status=row.get("status")
    if not isinstance(status,str) or status.strip().casefold() not in {"scheduled","tbd","time tbd","date tbd","pre-game","pregame"}:
        return False
    teams=mapping(row.get("teams"))
    for side in ("home","away"):
        team=mapping(teams.get(side))
        name=team.get("name")
        if isinstance(name,str) and name.strip().casefold() in {"tbd","to be determined","undetermined","team tbd"}:
            return True
    return False


def participant_code(row):
    teams=mapping(mapping(row).get("teams"))
    a,b=mapping(teams.get("home")),mapping(teams.get("away"))
    if not a or not b:
        return "MISSING_EVENT_PARTICIPANT"
    names=a.get("name"),b.get("name")
    if not all(isinstance(x,str) and x.strip() for x in names):
        return "MISSING_PARTICIPANT_NAME"
    if names[0]==names[1]:
        return "DUPLICATE_PARTICIPANT_NAME"
    ids=text_id(a.get("id")),text_id(b.get("id"))
    if ids[0] and ids[0]==ids[1]:
        return "DUPLICATE_PARTICIPANT_ID"
    return "INVALID_EVENT_PARTICIPANTS"


def event_reference(row, sports=False):
    row = mapping(row)
    sport = row.get("sport")
    eid = text_id(row.get("id" if sports else "event_id"))
    # IDs only; no raw provider messages, team names, URLs or personal data.
    if isinstance(sport, str) and sport in SPORTS and eid and re.fullmatch(r"[A-Za-z0-9_-]{1,40}", eid):
        return sport + "/" + eid
    return None


def same_sides(a, b):
    if not a or not b:
        return False
    # Stable provider team IDs take precedence; exact names otherwise.
    return a[2:] == b[2:] if all(a[2:] + b[2:]) else a[:2] == b[:2]


class Reader:
    """Two attempts for transient filesystem failures only; no provider retries."""
    def __init__(self, root, *, sleeper=time.sleep):
        self.root = Path(root)
        self.sleep = sleeper
        self.attempts = 0

    def load(self, filename):
        for attempt in range(MAX_ATTEMPTS):
            self.attempts += 1
            try:
                path = self.root / "public" / filename
                with path.open("rb") as f:
                    raw = f.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    return None, None, "SIZE_LIMIT"
                parsed = json.loads(raw)
                if not isinstance(parsed, dict):
                    return None, None, "INVALID_SCHEMA"
                return parsed, hashlib.sha256(raw).hexdigest(), None
            except FileNotFoundError:
                return None, None, "MISSING"
            except (UnicodeError, ValueError, RecursionError):
                return None, None, "INVALID_JSON"
            except OSError:
                if attempt + 1 < MAX_ATTEMPTS:
                    self.sleep(0.05)
        return None, None, "READ_ERROR"


def audit(root, now=None, *, reader=None):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("timezone required")
    now = now.astimezone(timezone.utc)
    reader = reader or Reader(root)
    findings = Counter()
    samples = {}
    sources, payloads = {}, {}

    def issue(level, source, code, event=None):
        key = (level, source, code)
        findings[key] += 1
        if event and len(samples.setdefault(key, [])) < 10 and event not in samples[key]:
            samples[key].append(event)

    for name, (filename, timestamp, rows_key) in SPECS.items():
        data, digest, error = reader.load(filename)
        meta = sources[name] = {"sha256": digest, "rows": None, "freshness": "UNKNOWN"}
        if error:
            issue("ERROR", name, error)
            continue
        if data.get("mode") != "TRACK_ONLY":
            issue("ERROR", name, "MODE_MISMATCH")
        rows = data.get(rows_key)
        if not isinstance(rows, list):
            issue("ERROR", name, "INVALID_ROWS")
            continue
        meta["rows"] = len(rows)
        generated = stamp(data.get(timestamp))
        if generated is None:
            issue("ERROR", name, "INVALID_TIMESTAMP")
        else:
            meta["observed_utc"] = generated.isoformat()
            age = (now - generated).total_seconds()
            meta["age_minutes"] = round(age / 60, 2)
            if age < -60:
                meta["freshness"] = "FUTURE"
                issue("ERROR", name, "FUTURE_SNAPSHOT")
            elif age > FRESH_MINUTES * 60:
                meta["freshness"] = "STALE"
                issue("WARN", name, "STALE_SNAPSHOT")
            else:
                meta["freshness"] = "FRESH"
        # Outcome count is eligible research forecasts; totals count is all rows.
        expected = sum(mapping(r).get("status") == "RESEARCH_FORECAST" for r in rows) if name == "outcomes" else len(rows)
        if name != "sports" and data.get("prediction_count") != expected:
            issue("ERROR", name, "COUNT_MISMATCH")
        payloads[name] = data

    schedule = {}
    ambiguous = set()
    unresolved = set()
    sports = payloads.get("sports", {})
    feeds = mapping(sports.get("feeds"))
    if sports:
        for sport in sorted(SPORTS):
            if mapping(feeds.get(sport)).get("status") != "CONNECTED":
                issue("WARN", "sports", "FEED_NOT_CONNECTED")
        if not any(mapping(feeds.get(sport)).get("status") == "CONNECTED" for sport in SPORTS):
            issue("ERROR", "sports", "ALL_FEEDS_UNAVAILABLE")
    for row in sports.get("games", []):
        k = identity(row, True)
        pair = sides(mapping(row), True)
        if k and scheduled_placeholder(row):
            unresolved.add(k[:2])
            issue("WARN", "sports", "SCHEDULED_PARTICIPANTS_UNRESOLVED", event_reference(row,True))
            continue
        if k is None or pair is None:
            row = mapping(row)
            code = "INVALID_EVENT_IDENTITY" if k is None else participant_code(row)
            issue("ERROR", "sports", code, event_reference(row, True))
            continue
        base = k[:2]
        if base in schedule:
            issue("ERROR", "sports", "DUPLICATE_EVENT", event_reference(row, True))
            if schedule[base] != (k[2], pair):
                ambiguous.add(base)
                issue("ERROR", "sports", "CONFLICTING_EVENT_IDENTITY", event_reference(row, True))
        else:
            schedule[base] = (k[2], pair)

    for name in ("outcomes", "totals"):
        seen = set()
        for row in payloads.get(name, {}).get("predictions", []):
            row = mapping(row)
            k = identity(row)
            pair = sides(row)
            if k is None or pair is None:
                issue("ERROR", name, "INVALID_EVENT", event_reference(row))
                continue
            # Totals legitimately include multiple markets for the same game.
            market = row.get("market")
            if name == "totals" and not isinstance(market, str):
                issue("ERROR", name, "INVALID_MARKET")
                continue
            unique = k[:2] + ((market,) if name == "totals" else ())
            if unique in seen:
                issue("ERROR", name, "DUPLICATE_FORECAST")
            seen.add(unique)
            if row.get("mode") != "TRACK_ONLY":
                issue("ERROR", name, "ROW_MODE_MISMATCH")
            predicted = stamp(row.get("prediction_utc"))
            if predicted is None or predicted >= k[2] or predicted > now + timedelta(minutes=1):
                issue("ERROR", name, "INVALID_FORECAST_TIMING")
            if k[:2] in unresolved and (row.get("status") == "RESEARCH_FORECAST" or row.get("selection") in ("OVER","UNDER")):
                issue("ERROR", name, "FORECAST_FOR_UNRESOLVED_EVENT", event_reference(row))
            match = schedule.get(k[:2])
            # Different snapshots cover different game windows; absence alone is not a mismatch.
            if match and k[:2] not in ambiguous:
                if match[0] != k[2] or not same_sides(match[1], pair):
                    issue("ERROR", name, "SCHEDULE_IDENTITY_MISMATCH", event_reference(row))
            if name == "outcomes" and row.get("status") == "RESEARCH_FORECAST":
                p, q = row.get("raw_home_probability"), row.get("raw_away_probability")
                if not (numeric(p) and numeric(q) and 0 <= p <= 1 and 0 <= q <= 1 and abs(p+q-1) < 1e-6):
                    issue("ERROR", name, "INVALID_PROBABILITY")
                elif row.get("predicted_winner") != (pair[0] if p > q else pair[1] if q > p else None):
                    issue("ERROR", name, "WINNER_PROBABILITY_MISMATCH")
            if name == "totals" and row.get("selection") in ("OVER", "UNDER"):
                if not (numeric(row.get("line")) and numeric(row.get("projected_total"))):
                    issue("ERROR", name, "TOTAL_WITHOUT_LINE")

    outcome = payloads.get("outcomes", {})
    if outcome:
        ledger = outcome.get("pick_ledger")
        if outcome.get("lock_policy") != 1 or not isinstance(ledger, dict):
            issue("ERROR", "locks", "LOCK_LEDGER_UNAVAILABLE")
        else:
            locked = {}
            for key, row in ledger.items():
                row = mapping(row)
                k = identity(row)
                if k is None or key != f"{k[0]}/{k[1]}/{k[2].isoformat()}":
                    issue("ERROR", "locks", "INVALID_LOCK_KEY")
                    continue
                if row.get("locked") is not True:
                    continue
                locked[key] = row
                current_cutoff = k[2] - timedelta(minutes=60)
                recorded_cutoff = stamp(row.get("cutoff_utc"))
                # Historical records can use the earlier 30-minute rule. Flag, do
                # not rewrite or give these records current-policy certification.
                if recorded_cutoff == k[2] - timedelta(minutes=30):
                    issue("WARN", "locks", "LEGACY_30_MINUTE_CUTOFF")
                elif recorded_cutoff != current_cutoff:
                    issue("ERROR", "locks", "INVALID_CUTOFF")
                predicted, observed = stamp(row.get("prediction_utc")), stamp(row.get("observed_utc"))
                if predicted is None or observed is None or recorded_cutoff is None or not predicted <= observed <= recorded_cutoff:
                    issue("ERROR", "locks", "POST_CUTOFF_OR_INVALID_LOCK")
                if observed is not None and observed > current_cutoff and recorded_cutoff != current_cutoff:
                    issue("WARN", "locks", "NOT_CURRENT_POLICY_ELIGIBLE")
                confirmation = stamp(row.get("lock_confirmed_utc"))
                if row.get("lock_confirmed_utc") is None:
                    issue("WARN", "locks", "CONFIRMATION_UNRECORDED")
                elif confirmation is None or recorded_cutoff is None or confirmation > now + timedelta(minutes=1):
                    issue("ERROR", "locks", "INVALID_CONFIRMATION")
                elif confirmation < recorded_cutoff:
                    # Mirror the current engine's pre-cutoff seal contract. This
                    # validates the recorded evidence, NOT remote publication.
                    early_valid = (
                        recorded_cutoff == current_cutoff
                        and recorded_cutoff - timedelta(minutes=EARLY_SEAL_MINUTES) <= confirmation
                        and predicted is not None and observed is not None
                        and predicted <= observed <= confirmation
                        and confirmation - observed <= MAX_SEAL_CANDIDATE_AGE
                        and row.get("seal_reason") == "PRE_CUTOFF_PERSISTED_CANDIDATE"
                        and row.get("lock_confirmation_status") == "ON_TIME"
                        and row.get("precutoff_observation_verified") is True
                        and stamp(row.get("effective_cutoff_utc")) == recorded_cutoff
                        and eligible(row, observed)
                    )
                    if not early_valid:
                        issue("ERROR", "locks", "INVALID_CONFIRMATION")
                elif confirmation > recorded_cutoff:
                    issue("WARN", "locks", "LATE_CONFIRMATION")
            lock_fields = ("home", "away", "predicted_winner", "prediction_utc",
                           "raw_home_probability", "raw_away_probability", "model_sha256")
            for row in outcome["predictions"]:
                row = mapping(row)
                k = identity(row)
                if not k:
                    continue
                saved = locked.get(f"{k[0]}/{k[1]}/{k[2].isoformat()}")
                if saved and (row.get("locked") is not True or
                              any(row.get(field) != saved.get(field) for field in lock_fields)):
                    issue("ERROR", "locks", "LOCKED_FORECAST_DIFFERS")
                if row.get("locked") is True and not saved:
                    issue("ERROR", "locks", "LOCKED_FORECAST_NOT_IN_LEDGER")
            results = outcome.get("locked_results")
            if not isinstance(results, list):
                issue("ERROR", "locks", "LOCKED_RESULTS_UNAVAILABLE")
            else:
                graded = set()
                for row in results:
                    row = mapping(row)
                    k = identity(row)
                    key = f"{k[0]}/{k[1]}/{k[2].isoformat()}" if k else None
                    saved = locked.get(key)
                    if not saved or key in graded or any(row.get(f) != saved.get(f) for f in lock_fields):
                        issue("ERROR", "locks", "LOCKED_RESULT_DIFFERS")
                    graded.add(key)
                if set(locked) - graded:
                    issue("ERROR", "locks", "LOCKED_RESULT_MISSING")

    details = [{"severity": level, "source": source, "code": code, "count": count,
                **({"sample_event_ids": samples[(level, source, code)]} if samples.get((level, source, code)) else {})}
               for (level, source, code), count in sorted(findings.items())]
    errors = sum(x["count"] for x in details if x["severity"] == "ERROR")
    warnings = sum(x["count"] for x in details if x["severity"] == "WARN")
    return {"schema": 1, "agent_version": VERSION, "observed_utc": now.isoformat(),
            "mode": "READ_ONLY", "status": "BLOCKED" if errors else "DEGRADED" if warnings else "OK",
            "errors": errors, "warnings": warnings, "provider_calls": 0, "llm_calls": 0,
            "read_attempts": reader.attempts, "sources": sources, "findings": details}


class Memory:
    """Local SQLite audit history; stores aggregate telemetry, never forecast rows."""
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.path, timeout=5)
        try:
            db.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, observed TEXT NOT NULL, status TEXT NOT NULL, report TEXT NOT NULL, terms TEXT NOT NULL, UNIQUE(observed, report))")
            with db:
                yield db
        finally:
            db.close()

    def record(self, report):
        with self.connect() as db:
            labels = [report["status"], *report["sources"]]
            for finding in report["findings"]:
                labels.extend(finding[key] for key in ("severity", "source", "code"))
            terms = set()
            for label in labels:
                label = label.lower()
                terms.add(label)
                terms.update(label.split("_"))
            db.execute("INSERT OR IGNORE INTO runs(observed,status,report,terms) VALUES(?,?,?,?)",
                       (report["observed_utc"], report["status"], json.dumps(report, sort_keys=True),
                        " " + " ".join(sorted(terms)) + " "))

    def recent(self, limit=10):
        with self.connect() as db:
            rows = db.execute("SELECT report FROM runs ORDER BY observed DESC,id DESC LIMIT ?", (bounded_limit(limit),)).fetchall()
        return [json.loads(r[0]) for r in rows]

    def search(self, query, limit=10):
        # Fixed vocabulary, literal terms, no model/tool execution or arbitrary SQL.
        terms = re.findall(r"[a-zA-Z0-9_]+", query[:200])[:8]
        if not terms:
            return []
        with self.connect() as db:
            clauses = " AND ".join("instr(terms, ?) > 0" for _ in terms)
            rows = db.execute("SELECT report FROM runs WHERE " + clauses +
                              " ORDER BY observed DESC,id DESC LIMIT ?",
                              (*[" " + t.lower() + " " for t in terms], bounded_limit(limit))).fetchall()
        return [json.loads(r[0]) for r in rows]


def bounded_limit(value):
    return max(1, min(int(value), 20))


def context(memory, query, budget=4000):
    """Return complete JSON evidence within a UTF-8 byte budget (not a token count)."""
    budget = min(16000, max(256, int(budget)))
    result = {"instructions": PROMPT, "telemetry": [], "omitted": 0}
    reports = memory.search(query, 20) if query else memory.recent(20)
    result["omitted"] = len(reports)
    def encoded(obj):
        return json.dumps(obj, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    if len(encoded(result)) > budget:
        return {"error": "CONTEXT_BUDGET_TOO_SMALL"}
    for report in reports:
        candidate = {**result, "telemetry": result["telemetry"] + [report], "omitted": result["omitted"] - 1}
        if len(encoded(candidate)) <= budget:
            result = candidate
        else:
            break
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--db", type=Path, help="local operations telemetry database")
    actions = parser.add_subparsers(dest="action", required=True)
    check = actions.add_parser("audit", help="validate existing local snapshots and record telemetry")
    check.add_argument("--now", help="explicit UTC observation timestamp for reproducible tests")
    check.add_argument("--strict", action="store_true", help="exit 2 on blocking validation findings")
    check.add_argument("--no-record", action="store_true")
    hist = actions.add_parser("history")
    hist.add_argument("--limit", type=int, default=10)
    search = actions.add_parser("search")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    ctx = actions.add_parser("context")
    ctx.add_argument("query", nargs="?", default="")
    ctx.add_argument("--budget", type=int, default=4000)
    args = parser.parse_args(argv)
    db_path = args.db or args.root / "backend_state" / "agent_ops.sqlite3"
    # Prevent accidental overwriting of repo snapshots with a SQLite file.
    public = (args.root / "public").resolve()
    if db_path.resolve().is_relative_to(public):
        parser.error("operations database must be outside public/")
    memory = Memory(db_path)
    if args.action == "audit":
        now = stamp(args.now) if args.now else None
        if args.now and now is None:
            parser.error("--now must have an explicit timezone")
        result = audit(args.root, now)
        if not args.no_record:
            memory.record(result)
    elif args.action == "history":
        result = memory.recent(args.limit)
    elif args.action == "search":
        result = memory.search(args.query, args.limit)
    else:
        result = context(memory, args.query, args.budget)
    print(json.dumps(result, separators=(",", ":"), ensure_ascii=True, allow_nan=False))
    return 2 if args.action == "audit" and args.strict and result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
