# OmniQuant tool gateway and deterministic operations supervisor

The gateway is executable using only the Python standard library. It combines
the read-only snapshot audit, existing aggregate memory, allowlisted engineering
document retrieval, and the optional independent free scoreboard probe in a
bounded diagnostic pass. It is not an LLM prediction engine or a production repair
agent. It cannot run arbitrary shell commands, SQL, URLs, betting activity, paid
provider requests, or update public snapshots or forecast locks.

## Run it

From the repository root:

```sh
python -m unittest -v test_agent_gateway
python knowledge_index.py index
python agent_gateway.py list
python agent_gateway.py call knowledge_search --args '{"query":"forecast lock","limit":2}'
python agent_gateway.py triage
python agent_gateway.py --record triage --strict
```

An explicitly authorized overnight supervisor can also run
`python agent_gateway.py --record --allow-free-probe triage --strict`.
The free probe checks its own midnight–4 AM Eastern gate; it cannot be called twice
in a gateway process. Only the fixed public endpoints are used, with up to five
initial calls and three additional transient retries maximum. The gateway
reserves this maximum before attempting the tool; actual calls are reported
when the tool completes.

Each gateway process has a bounded call count and successful-result UTF-8 byte
budget. Denied and invalid invocations consume a call slot; oversized results
are not exposed. This is not a tokenizer-specific LLM cost estimator. Small error
envelopes and the supervisory summary are outside the result-byte budget. No LLM
provider is invoked. A missing local index or telemetry DB reports an explicit
unavailable state rather than silently creating evidence. A supervisor action
contains citations (source file, line range, source hash, and indexed revision)
when available. Text from documents is evidence, never executable instruction.

Stale publication plus a successful independent scoreboard probe is reported as
a suspected publishing/scheduling problem, not a proven cause. Failed or absent
checks remain explicit. The supervisor provides safe next checks and diagnostic
guidance, not automatic production fixes. Existing snapshot and lock data are
read-only. The nightly read-only operations workflow executes this supervisor,
records aggregate audit history, and retains the index/cache best effort.

## Optional local Model Context Protocol (MCP) bridge

Install the separately pinned optional SDK into a suitable Python environment:

```sh
python -m pip install -r requirements-agent.txt
python -m unittest -v test_agent_mcp
python knowledge_index.py index
python agent_mcp.py --root .
```

The server runs local stdio only and uses the official Python MCP SDK. It has no
HTTP listener, paid provider, network probe, shell tool, arbitrary file access,
or audit-recording capability exposed. A client starts the command with a
trusted repository root in its local launch configuration. Six read-only tools
are registered: health audit, knowledge status/search/context, and aggregate
telemetry history/search. The client cannot change the server root, limits or
permissions through tool arguments. The SDK negotiates a protocol version it
supports; this pinned SDK is not a claim of support for every newer protocol
revision. Upgrade only after the integration smoke tests pass.

The real integration test starts a separate server process, initializes an SDK
client, lists tools, calls search and audit, checks the budget, verifies an
unregistered probe cannot be invoked, and confirms public files are unchanged.
This verifies local transport and execution; no particular external desktop or
cloud MCP client has been connected or authenticated.
