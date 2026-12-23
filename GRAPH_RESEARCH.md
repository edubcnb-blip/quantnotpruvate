# Local LangGraph orchestration experiment

This optional workflow runs actual LangGraph locally using a fixed acyclic graph:
audit -> conditional plan -> retrieve -> review -> finish. A tool failure routes
straight to a blocked report. A distinct reviewer independently checks every
retrieved citation against the current allowlisted source bytes, hash, line span,
and exact chunk. Stale or fabricated citations are dropped and unsupported
actions are explicitly identified. Source integrity is not semantic proof that
the source endorses the recommendation.

No LLM, remote graph, external data request, paid API, secret, wagering, lock
write, or production fix is used or authorized. LangSmith tracing is disabled
programmatically, no cloud checkpointer is configured, and the shared gateway
enforces bounded calls and result bytes. The optional graph is a shadow
diagnostic experiment, not a replacement for the existing nightly supervisor.

From the repository root:

```sh
python -m pip install -r requirements-graph.txt
python -m unittest -v test_agent_graph
python knowledge_index.py index
python agent_graph.py
```

The separate PR/manual CI runs the actual optional dependency and tests dirty
source rejection, safe stop paths, budgets, and byte-for-byte public snapshot
immutability. It then runs the graph on the approved repository snapshots.
There is no claim of LLM or independent multi-model agents in this experiment.
