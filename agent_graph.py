"""Optional local LangGraph diagnostic workflow, not a prediction or repair agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TypedDict
import json
import sys

from agent_gateway import Gateway, Usage, guidance
from knowledge_index import DOCUMENTS, MAX_DOC, chunks, digest


class State(TypedDict, total=False):
    health: dict | None
    actions: list[dict]
    candidates: list[list[dict]]
    trace: list[dict]
    review: dict
    report: dict


def verify_passage(root, row):
    """Check retrieved content against the current allowlisted source, not the index."""
    if not isinstance(row, dict):
        return None
    source = row.get("source")
    if not isinstance(source, str) or source not in DOCUMENTS:
        return None
    root = Path(root).resolve()
    path = root / source
    try:
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            return None
        with path.open("rb") as handle:
            raw = handle.read(MAX_DOC + 1)
        if len(raw) > MAX_DOC or digest(raw) != row.get("sha256"):
            return None
        a, b, body = row["start_line"], row["end_line"], row["text"]
        if type(a) is not int or type(b) is not int or not isinstance(body, str):
            return None
        if (a, b, body) not in chunks(raw.decode("utf-8")):
            return None
        revision = row.get("revision")
        if revision is not None and (not isinstance(revision, str) or len(revision) != 40
                                     or any(c not in "0123456789abcdefABCDEF" for c in revision)):
            return None
        return {"source": source, "start_line": a, "end_line": b,
                "sha256": row["sha256"], "revision": revision}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def run_graph(root, max_calls=8, max_bytes=16000):
    """Run one fixed, acyclic, read-only graph. No provider requests or tracing."""
    from langgraph.graph import StateGraph, START, END
    from langsmith import tracing_context

    gateway = Gateway(Path(root), Usage(max_calls, max_bytes),
                      allow_free_probe=False, record_audit=False)

    def audit_node(state):
        response = gateway.call("health_audit")
        event = {"node": "audit", "ok": response["ok"]}
        if not response["ok"]:
            event["error"] = response["error"]
        return {"health": response.get("result"), "trace": [event]}

    def plan_node(state):
        return {"actions": guidance(state["health"], None),
                "trace": state["trace"] + [{"node": "plan", "ok": True}]}

    def retrieve_node(state):
        candidates, trace = [], list(state["trace"])
        for action in state["actions"][:3]:
            response = gateway.call("knowledge_context",
                                    {"query": action["query"], "limit": 2, "budget": 4000})
            rows = response.get("result", {}).get("evidence", [])
            candidates.append(rows if isinstance(rows, list) else [])
            event = {"node": "retrieve", "action": action["code"], "ok": response["ok"]}
            if not response["ok"]:
                event["error"] = response["error"]
            trace.append(event)
        return {"candidates": candidates, "trace": trace}

    def review_node(state):
        reviewed = []
        accepted = rejected = missing = 0
        for i, action in enumerate(state["actions"]):
            rows = state["candidates"][i] if i < len(state["candidates"]) else []
            evidence = []
            for row in rows:
                cite = verify_passage(gateway.root, row)
                if cite is None:
                    rejected += 1
                else:
                    accepted += 1
                    evidence.append(cite)
            if not evidence:
                missing += 1
            reviewed.append({**{k: v for k, v in action.items() if k != "query"},
                             "evidence": evidence,
                             "evidence_status": "SOURCE_VERIFIED" if evidence else "UNVERIFIED"})
        review = {"accepted": accepted, "rejected": rejected, "actions_without_evidence": missing,
                  "method": "CURRENT_SOURCE_HASH_AND_EXACT_PASSAGE", "semantic_verification": False}
        return {"actions": reviewed, "review": review,
                "trace": state["trace"] + [{"node": "review", "ok": rejected == 0 and missing == 0}]}

    def finish_node(state):
        health = state.get("health")
        status = health["status"] if health else "BLOCKED"
        if status == "OK" and any(not t["ok"] for t in state["trace"]):
            status = "DEGRADED"
        return {"report": {"mode": "LANGGRAPH_DIAGNOSTIC_SHADOW",
                           "status": status, "audit": health,
                           "actions": state.get("actions", []),
                           "review": state.get("review"),
                           "trace": state["trace"] + [{"node": "finish", "ok": True}],
                           "usage": gateway.usage.snapshot(),
                           "repairs_applied": 0, "predictions_changed": 0}}

    graph = StateGraph(State)
    for name, node in (("audit", audit_node), ("plan", plan_node), ("retrieve", retrieve_node),
                       ("review", review_node), ("finish", finish_node)):
        graph.add_node(name, node)
    graph.add_edge(START, "audit")
    graph.add_conditional_edges("audit", lambda state: "plan" if state.get("health") else "finish",
                                {"plan": "plan", "finish": "finish"})
    graph.add_edge("plan", "retrieve")
    graph.add_edge("retrieve", "review")
    graph.add_edge("review", "finish")
    graph.add_edge("finish", END)
    # Disable LangSmith programmatically, including when a caller enabled tracing.
    # No hosted graph, remote agent, checkpointer, model, or web tool is involved.
    with tracing_context(enabled=False):
        result = graph.compile().invoke({"trace": []}, config={"recursion_limit": 8})
    return result["report"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--max-calls", type=int, default=8)
    parser.add_argument("--max-bytes", type=int, default=16000)
    args = parser.parse_args(argv)
    try:
        result = run_graph(args.root, args.max_calls, args.max_bytes)
    except ImportError:
        print(json.dumps({"status": "BLOCKED", "reason": "OPTIONAL_LANGGRAPH_DEPENDENCY_MISSING"}))
        return 2
    except ValueError:
        print(json.dumps({"status": "BLOCKED", "reason": "INVALID_CONFIGURATION"}))
        return 2
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, separators=(",", ":")))
    return 2 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
