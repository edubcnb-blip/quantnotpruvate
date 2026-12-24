# Agent 01 — Deployment, scheduler and publication

**DEGRADED** | December 24, 2026 Eastern | pinned main 1c9d986fff715e17eef1cff4d78d87ed61ed24cd

Independent inspection of Actions [run 51523642285](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51523642285), workflow and pinned production JSON: 01:07–01:08 ET, all 19 job steps successful, 79 tests passed. Push log 06:08:46.745Z published 9a480da..1c9d986. Sports snapshot 01:08:01, models/outcomes 01:08:24; 37 upcoming Champion forecasts, 122 totals forecasts, 5/5 ESPN sports feeds reported connected (99 feed inventory games). TRACK_ONLY; Champion uncertified/un-calibrated. Torch snapshot Dec 18 22:52 ET, stale ~5 days. Challenger model and archive cache misses; paired 0.

Nominal cron every 15m at 0,15,30,45 UTC. Actual consecutive success runs #51425270829 Dec23 14:59 ET, #51470431061 Dec23 19:10 ET, #51523642285 Dec24 01:07 ET: 4h11m, 5h57m gaps. Root cause not proven; green workflow and schedule definition do not prove execution at cadence.
PR #71 initially open, mixed Challenger/Torch and Champion changes. Deployment endpoint inaccessible; Agent04 independently tested public dashboard. No credentials, paid provider requests, workflow dispatch or production change from Agent01.

P0: investigate scheduler jitter/missed runs; add no-provider freshness watchdog (>45m warning, >90m severe); verify published vs served generated timestamps and origin. Consider off-minute cadence and monitor actual gaps. 1–3h engineering, 24h monitoring. P0: review Champion-only PR before any merge; test CI and verify browser/public data. Historical totals 240W/201L (54.42% decided), 57 no calls / 38 pending; not ROI. 
