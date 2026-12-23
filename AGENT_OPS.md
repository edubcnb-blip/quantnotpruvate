# OmniQuant offline operations agent v1

This is a read-only operations tool, not a prediction engine. It requires Python 3.11+
and no third-party packages. It does not call an LLM, any external provider, or a wagering API.
It never repairs or replaces published snapshots, alters locked picks, or promotes a model.

## Run from the repository root

```sh
python -m unittest -v test_agent_ops
python agent_ops.py audit
python agent_ops.py audit --strict
python agent_ops.py history --limit 5
python agent_ops.py search STALE_SNAPSHOT
python agent_ops.py context "locks" --budget 4000
```

Use `--root /path/to/checkout` before the action if running elsewhere.
Use `audit --no-record` to avoid creating the local SQLite database. Audit exits 0
by default; `--strict` exits 2 on blocking findings. Warnings (e.g. stale snapshot or late
lock confirmation) produce DEGRADED; errors produce BLOCKED; neither changes input files.
A missing or malformed snapshot is an error, not an empty slate. All observations are
timestamped, with source-file SHA-256 values. The tool reads three known local exports and
retries transient filesystem failures once. It has a 32 MiB/file limit. It does not retry
provider API calls or modify quota policy.

## Coverage

- Independent ESPN scoreboard health: `python free_feed_probe.py` shows the plan;
  `python free_feed_probe.py --live` performs five fixed free scoreboard reads
  inside the midnight–4 AM Eastern window only. At most three extra transient
  retries are allowed globally (one per sport); 401/403/429 stops the remaining
  provider requests. No redirects, provider credentials or paid-market calls.
  The nightly workflow logs actual coverage and explicit errors; outside-window
  runs are visibly skipped. Retry recovery is for the diagnostic feed reads,
  not an automatic repair of production snapshots or forecasts.
- Existing sports, outcome and totals snapshots: schema, freshness, mode, counts, duplicate
  event IDs/markets, and matching game IDs, starts and home/away orientation when shared.
- Forecast timestamps, winner/probability consistency, and required lines for totals calls.
- Pick-ledger key, cutoff, timing and confirmation consistency; comparison to the locked
  result list and current forecasts. Late confirmation is a warning even when the underlying
  saved selection was pre-cutoff. Missing archival confirmation timestamps and historical
  30-minute cutoff records are reported separately and are not certified under today's
  60-minute rule. This is detection, not retroactive repair.
- Aggregate SQLite telemetry (including up to ten sanitized public event IDs for identity findings) in `backend_state/agent_ops.sqlite3`, with bounded recent history,
  keyword search, and a byte-limited evidence context. The prompt is a template only; no LLM
  is invoked. The context byte cap is not a model-specific token estimator.
- The operations CLI and optional unified tool gateway provide only explicitly allowed commands. See [AGENT_GATEWAY.md](AGENT_GATEWAY.md) for deterministic triage, call budgets and the local read-only MCP service. No arbitrary shell, SQL, or model actions.
- The separate GitHub Actions workflow runs unit tests and an offline audit for this change's
  pull requests, and runs each night at 00:30 EST / 01:30 EDT after merge. The scheduled
  audit reports blocking findings via its status. A dedicated Actions cache preserves aggregate
  telemetry on a best-effort basis (cache eviction is possible); the local SQLite file is durable
  while retained. It never stores personal wagering information or credentials.
- Scope is diagnostic: snapshot absence across differently scoped feeds is not a mismatch.
  It is not a live endpoint availability check, independent model certification, or a guarantee
  that all published data are accurate.

## Next phases

1. Integrate reviewed operations telemetry into an authenticated internal dashboard and add
   durable storage independent of the Actions cache.
2. Add constrained recovery for transient free-feed failures, with separate request budgets,
   backoff, idempotency and test fixtures. Do not auto-repair forecasts or consume paid credits.
3. Implement a document index and retrieval with source citations; lexical audit history is
   not a vector database or RAG.
4. Evaluate actual model gateways, orchestration, multi-agent research, and local model
   hardware only after existing guardrails and prospective evaluation gates are verified.
