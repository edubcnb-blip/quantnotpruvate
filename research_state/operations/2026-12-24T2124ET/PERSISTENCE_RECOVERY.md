# Champion operations checkpoint — 2026-12-24 21:24 ET

**Production degraded; data retention repair in PR #71, not yet merged at this checkpoint.** Pin main fd21d5dcafc1ef984f1c6bbee0f6c542f74a0027 and repair head 3b8aef806f66ba1c94503b8dac315f727e9b5db9.

## Actual observations
- Chrome live dashboard at 21:23:55 ET: v3.3.13 TRACK ONLY, 5/5 score feeds online, 3 games tracked, 2 live; actual and projected pace shown together, in-play price unavailable. Daily Report showed noon and 17:00 MISSED, 14:00 captured 14:49:57 ET (50m delayed).
- Pinned main public daily_report blob 6df2f3e3fc796cfb34ad6a4e15535831cb35a0ab confirms those three statuses. Permanent Dec24 archive blob ea376fdc8ac9d654f31c8fc40cf1ad44d0f4dd54 contains only 14:00: two missed slots silently absent from durable archive. Root cause: publisher only stored completed successful captures; previous day missing slots lost at rollover.
- Backend GitHub scheduled runs: 51598957793 08:53:53 ET; 51655949361 14:49:05 ET; 51689966933 18:56:31 ET, all successful but hours apart. Cron is configured every 15 minutes. Cause of delay unproven; scheduler unreliable. Latest Champion generation 18:57:13 ET, model v1.6_raw, 36 forecast rows, 534 results, 409 recorded locks (115 LATE, 294 missing confirmation, 0 labeled ON_TIME). Source blob 34d60d58421880a1c113d6ef05964d4bc4c9d40a. Older labels untouched. 119 total rows, zero recorded decimal price; blob ac6257817cbed8ec4a5bcabfa374cef146ceb7ad. Provider metadata says cached 381 credits remaining, zero actual upstream requests on that run, verification window limit zero; not proof authenticated or current prices.

## Repairs prepared and committed
- PR 71 integrated current main without overwriting changed runtime artifacts; all 20 earlier patch paths checked against base/current main before port. Nine new/modified sources hashed and remote blob SHA matched local bytes.
- Daily slot archive retains MISSED/RECORDED statuses across date rollover; no fictional prediction or timestamp. Backend run receipt captures source timestamps, SHA256, public research/forecast/price/lock/result rows in compressed archive and verifies remote-main receipt and snapshot after commit. Actual served time remains separately verified.
- Pre-collection lock seal can be 15 minutes early if an already persisted candidate is <=30 minutes old; preserves previous history and distinguishes actual code seal from verified publication. No increase to quota; code-push backend explicitly free-only.
- Actual offline verification: 16/16 targeted Python tests and compile passed; worker tests 8/8 and segment UI cases 9/9 passed. Workflow YAML parsed. Exact repair head CI at checkpoint: outcome, history, intelligence, audit and odds passed; dashboard pending.

## Remaining gates
Merge only after exact head CI, check actual successful push backend and verifiable receipt in main, check live Worker UI/data provenance; separately fix dependable scheduler failover and confirm fresh priced feeds within existing authorized quotas. Cloudflare static UI may require separate deployment; do not infer from main merge. No production certification, no model promotion, no paid calls or private bankroll data stored here.
