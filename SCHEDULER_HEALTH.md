# Read-only backend scheduler and snapshot diagnostics

The backend is configured to run every 15 minutes. The observer flags a
**schedule gap** when the most recent observed scheduled run was created more
than 45 minutes ago (expected 15 minutes plus 30 minutes grace). It keeps
scheduled triggers separate from manual and push-triggered runs, records the
latest successful run, and distinguishes in-progress, overdue, and unsuccessful
runs from a lack of run metadata. It recomputes snapshot ages from source
timestamps rather than trusting a stale freshness label.

A gap is an observation of GitHub's run history, not proof of a specific
scheduler cause or of unavailable external feeds. A successful job plus stale
checkout is explicitly only a correlation, especially for a PR checkout that
may predate the backend's latest publication commit. Missing, malformed, or
unavailable metadata is reported as unverified, never a confirmed outage.

## Execute

```sh
python -m unittest -v test_scheduler_health
python agent_gateway.py triage > /tmp/omniquant-triage.json
python scheduler_health.py --runs-json /path/to/backend-runs.json --audit-json /tmp/omniquant-triage.json
```

Alternatively, from an authorized environment, use `--github` instead of
`--runs-json`. The fixed GitHub metadata GET takes at most eight seconds for a
connection and reads at most 2 MiB, uses no redirects or retries, and returns
only validated run identifiers/statuses/timestamps from a bounded page. The
optional GITHUB_TOKEN is read from the environment and never logged. No game
feeds, odds providers, LLMs, run dispatch, cancellations, or repairs are invoked.

The existing read-only operations workflow runs this observer once after the
supervisor. PR CI explicitly validates the real GitHub metadata read and the
existing snapshot audit. Nightly execution records the diagnostic in the GitHub
job logs without dispatching the backend or increasing quota consumption.
Only read access to GitHub Actions metadata is added. Backend schedule,
prediction models, forecast locks, and snapshot publication are unchanged.
