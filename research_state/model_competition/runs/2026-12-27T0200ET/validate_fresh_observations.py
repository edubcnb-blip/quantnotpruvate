#!/usr/bin/env python3
"""Reconcile selected raw log lines and fresh run inventories; read-only evidence audit."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence", type=Path)
    a = p.parse_args()
    d = json.loads(a.evidence.read_text())
    inv = d["actions_inventory"]
    rows = inv["all_backend_logs"]
    checks = []

    def check(label, predicate):
        assert predicate, label
        checks.append(label)

    check("Complete incremental inventory <=100", inv["total_runs"] == 41 <= 100)
    check("16 unique backend jobs", len(rows) == inv["backend_run_count"] == 16 and len({r["run_id"] for r in rows}) == len({r["job_id"] for r in rows}) == 16)
    check("V4 verified/actual training skipped", inv["v4_run_count"] == 1 and {j["name"]: j["conclusion"] for j in inv["new_v4"]["jobs"]} == {"window": "success", "verify": "skipped", "train": "skipped"})
    check("Explicit deferred message", any(line.endswith("Outside approved overnight window; training deferred.") for line in inv["new_v4"]["window_logs"]))
    check("Artifact/release/manifest evidence unavailable, cache inventory unsupported", d["repository_access"]["artifact_count"] == d["repository_access"]["releases_count"] == 0 and not d["repository_access"]["recursive_tree"]["candidate_bundle_manifest_or_ledger_entries"] and d["repository_access"]["cache_inventory"]["status"] == "ACCESS_UNSUPPORTED")
    check("No frozen hash/cutoff", d["challenger_bundle_sha256"] is d["training_cutoff_utc"] is d["trained_utc"] is None)
    check("Newest backend separately selected", d["backend"] == rows[0])
    for x in rows:
        rid = x["run_id"]
        lines = x["log_lines"]
        check(f"{rid}: exact model/archive miss messages", x["model_restore"] == x["archive_restore"] == "MISS" and any(f"Cache not found for input keys: omniquant-v4-inference-{rid}, omniquant-v4-trained-" in l for l in lines) and any(f"Cache not found for input keys: omniquant-v4-inference-archive-{rid}, omniquant-audit-archive-" in l for l in lines))
        raw_shadow = json.loads(next(l.split("V4_SHADOW ",1)[1] for l in lines if "V4_SHADOW " in l))
        check(f"{rid}: raw log matches zero paired, no selection", raw_shadow == x["shadow"] and raw_shadow["version"] == d["model"] and raw_shadow["production"] == "UNCHANGED" and raw_shadow["production_selected"] == 0 and set(raw_shadow["sports"]) == {"NBA", "NFL", "NHL", "NCAAB", "NCAAF"} and all(v["paired"] == 0 and not v["cohorts"] for v in raw_shadow["sports"].values()))
    check("Latest per-sport counts reconcile", d["paired_by_sport"] == {k:v["paired"] for k,v in rows[0]["shadow"]["sports"].items()} and sum(d["paired_by_sport"].values()) == d["strict_paired_games"] == 0)
    check("All score components null, no promotion", len(d["metrics"]) == 6 and all(v is None for v in d["metrics"].values()) and d["strict_score"] is None and d["promotion"] == "INELIGIBLE")
    print(json.dumps({"status":"PASS_EVIDENCE_CONSISTENCY_ONLY","checks_passed":len(checks),"checks":checks,"network_calls":0,"model_replay":False,"strict_paired_games":0,"strict_score":None}, indent=2))


if __name__ == "__main__":
    main()
