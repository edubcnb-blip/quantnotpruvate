# Confirmed automatic recovery — 2026-12-26, observed 12:31–12:32 ET

Signed-in Cloudflare Observability (last hour): 4 Success, 0 Errors. Exact messages:
- 11:45:55.370 ET DISPATCHED_FREE_ONLY
- 12:00:55.378 ET HEALTHY run 51977509748 attempt 1
- 12:15:55.360 ET HEALTHY same run
- 12:30:55.366 ET HEALTHY same run
Earlier 11:30:55.425 ET pre-deploy CHECK_FAILED runs TypeError.

Actual backend [51977509748](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51977509748) SUCCESS, RECOVERY_ONLY true, gate true, 97 tests, remote evidence verification step success. Receipt captured 11:46:50 ET, source 9600f53dbe3a1e8506f1e358a72f160236f1b3fd; data commit d945d094785a2b4ca6c39bb87bd3b8d9591fe299 shown Ready and 100% on Cloudflare. Receipt https://github.com/edubcnb-blip/quantnotpruvate/blob/main/research_state/backend_runs/2026-12-26/51977509748.1.json . 83 winner forecasts, 55 ML pairs, 29/349 totals with price (8.31%), 0 props; all six saved sources fresh at capture. Free-only run intentionally omits Odds API key (authentication NOT_CONFIGURED within run, not proof of lost credential), 0 upstream prop attempts; both V4 cache restores missed.
Independent dashboard 12:31:09 ET: 5/5 score feeds, 26 current games, 1 live; visible NBA pregame price lines restored. Predictions UI visible 107 scheduled/82 research forecasts after first game start, 25 unavailable/tied, snapshot 11:46:37 ET. Explicitly stale by 12:31 observation. 12:30 cron considered 44-minute old receipt healthy; configured 45m AGE, 60m dispatch cooldown and 15m checks permit stale intervals. Need proactive deadline-aware refresh and verify subsequent actual cadence, noon/14:00/17:00 slots, immutable T-60 locks and coverage. All today's report slots were pending at 11:46 receipt; noon slot not verified thereafter. Keep issue #72 OPEN; one automatic success confirms transport recovery, not full operational certification. No paid calls, private ledger changes or Challenger changes.