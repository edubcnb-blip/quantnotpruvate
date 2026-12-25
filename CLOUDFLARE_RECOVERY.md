# Independent Cloudflare recovery
The existing 15-minute Worker cron checks for a completed successful backend run with an ET-dated immutable receipt, fresh capture and four fresh public research sources, correct identity and digest metadata. A missing or stale receipt can cause a single free-only workflow dispatch, unless a backend is active or a manual dispatch occurred in the preceding hour. The backend's own serialized guard checks the archived bytes/digests and rechecks source freshness before collecting; its recovery input excludes paid odds credentials. There is no public recovery endpoint or user-controlled URL.
 
## Installation and verification
- GitHub fine-grained token: select ONLY edubcnb-blip/quantnotpruvate, Actions read/write (implicit Metadata read), no other permission. Use an expiring credential; rotate before expiration and revoke the old credential. Do not use a classic token, repository Contents write, or any account-wide permission.
- Worker production secret binding: OMNIQUANT_RECOVERY_GH_TOKEN. Store only in encrypted Cloudflare secret storage, never in source, workflow output, public data, or chat.
- The scheduled handler emits one sanitized OMNIQUANT_EXTERNAL_RECOVERY line when invoked. A missing secret is NOT_CONFIGURED; invalid API response or token failure is CHECK_FAILED; neither will dispatch. Existing private refresh is separate.
- HEALTHY means the receipt and source metadata are recent and associated with a successful backend run, not that every sport or bet has odds. Full digest verification remains the backend's responsibility. If both watchdogs race, a second dispatch may be queued but the backend concurrency/guard prevents redundant collection while fresh.
- Verify a real scheduled invocation and remote backend archive after enabling; deployment alone is not evidence of successful execution. Record the token expiry and observed action in the operational report. No new paid Cloudflare service or odds calls are authorized.

## Isolated Worker previews
Wrangler 4.177 requires a `previews` block. The empty block deliberately keeps production cron, private Durable Object binding and recovery credential out of branch previews. Public assets remain top-level; private routes fail closed without their production secret/binding. Do not copy production credentials to Previews Base.
