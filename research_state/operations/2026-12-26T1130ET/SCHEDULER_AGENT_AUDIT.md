# Owner-directed schedule and role audit — 2026-12-26, 11:30 ET observation

Scope: public research project only; no private ledger, no paid subscriptions, no model changes.

## Observed production
Cloudflare signed-in Observability, last 24h at ~11:30 ET: 96 logged events, 46 categorized success, 50 error. Most recent four recovery entries 10:30:55.359, 10:45:55.353, 11:00:55.362, 11:15:55.441 EST all CHECK_FAILED, stage runs, error_type TypeError. The cron is firing, not proof of 46 successful recoveries: older events were logged at info even on failed checks. Exact underlying exception remains unknown.
Current config: Cloudflare */15, backend main.yml 7,22,37,52 each hour, existing guards unchanged. Prior manual audit 11:25:49 ET ESPN feeds 5/5, dashboard ONLINE, v3.3.13; model snapshot 10:21:39 stale. Backend [51967336172](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51967336172) success, 97 tests; archived receipt 83 available forecasts, 47 ML pairs, 27/349 priced total rows, 0 player offers. [Watchdog 51969513728](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51969513728) HEALTHY 10:39 ET; no proof of continuous cadence or automatic Cloudflare dispatch.

## Corrected agent schedule
Saved and read back at 11:29 ET: next recovery 2026-12-27T00:15:00-05:00 and competition 2026-12-27T02:00:00-05:00; recovery RRULE hours 0,3 minute 15. Repair handoff by 01:45, offline competition 02:00–03:00, acceptance 03:15, shutdown before 04:00. No new task. Existing production collection 24/7. No overlap by design; actual future timing yet unverified.

## Roles, actual evidence
01 infrastructure: repeated Cloudflare runs-stage TypeError, P0 proposed repair [PR76](https://github.com/edubcnb-blip/quantnotpruvate/pull/76), local node syntax + 32 mocked transport assertions passed. Exact-head CI 51975908805 in progress at this initial receipt. No deployment/actual scheduler fix certified at this capture.
02 feeds: all five score feeds connected, props unavailable with intentional outside-verification-window guard and unverified credential status for latest run; 27/349 priced total rows. No new feed repair.
03 locks/results: 0/418 timely confirmations in competition archive; 12 original and 8 locked prior grades reverted pending after start-time changes, no correction yet.
04 UI: independent browser observation dashboard and prediction/results tabs load, stale forecasts and partial markets; not an independent new agent run.
05 frozen Challenger: no authentic recovered model/hash/cutoff; audit 505 historic runs reported, no qualifying paired output. No retraining or promotion.
06 Champion: 1009 archived records replayed; 184/277 observed-lock diagnostic correct. NFL 13/14, NCAAB 135/188, NCAAF 2/4, NBA 18/37, NHL 16/34. Not certified realized betting performance.
07 independent score normalization: 9 tests reported passed; strict competition score unavailable, 0 matched comparisons. Read back scorecard and coordinator report on model-competition-reports at Dec26 02:00.
08 coordination: last 03:09 unattended recovery completed with zero new repairs/tests/deployments/saved scorecards; this manual intervention separate. Eight defined roles / two project automations, not 8 resident processes. Prior provisional Agent01 50/100 not re-scored without actual SLA evidence.

## Repair hypothesis
Pinned Cloudflare compatibility date 2026-12-03 predates documented redirect:error behavior change; manual mode refuses redirect by status rather than following, preserves credential-safety; explicit global receiver and safe surrounding-whitespace normalization. Exact worker cause not certified. Tests local only initially; verify exact-head CI and production scheduled outcome before closure. Issue #72 remains open.
