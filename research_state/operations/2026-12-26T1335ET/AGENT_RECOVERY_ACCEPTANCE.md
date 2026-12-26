# OmniQuant eight-agent recovery — Dec 26, 2026, 13:37 ET

**DEGRADED / not production-certified.** Owner-authorized daytime nonproduction repairs and evidence work only. No production merge or deployment in this session; preserve midnight–04:00 ET maintenance, 00:15–01:45 repair, 02:00–03:00 independent competition, 03:15 acceptance. No paid provider request, credential change, frozen model mutation, private ledger access or wager.

## Work executed and independently checked

- Agent 01: [PR77](https://github.com/edubcnb-blip/quantnotpruvate/pull/77) open, head `49468c4c6c4b6389045584a797e970b3c6447285`, exact-head [watchdog 51984206880](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51984206880) and [dashboard 51984206921](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51984206921) success, prior 42 JS / 8 Python offline tests. Changes reduce preventive recovery target 45→25 minutes, cooldown 60→30 minutes, detect due pending/awaiting report. Public archive acceptance remains 45m; this does not prove T−60. Current main pinned `6093e53f9c1f905aafb7973271c5e178e87e15ee`; intervening main commits changed data/receipts, not PR77 source files. Connector returned mergeable=false: verify branch conflicts/protection at release, no forced merge.
- Agent 02: new [PR78](https://github.com/edubcnb-blip/quantnotpruvate/pull/78) requires exact sport/event/start and both team identities before cached player-offer reuse, rejects ambiguous/malformed cache and malformed quotes, preserves captured observation time and recomputes game status counts after restore. 8 local player-history/results tests passed. No new provider requests and no override of quota guard; does not restore unavailable prices or props.
- Agent 03: same PR78 adds append-only observed final schedule/team conflict provenance and deduplication; prevents existing graded locks reverting to pending on ambiguous shifted finals; retains evidence in locked results. Exact identity remains mandatory, no automatic grading of shifted kickoff or backdating, no change to frozen prediction/probability/lock time. 17 local outcome/lock tests passed; full archive contract test was skipped locally but included in CI. Six source/test files exact remote readback; added read-only targeted CI workflow with no Odds API key or persisted checkout credentials. Current head `82a533b051c7f235c00e3ad04234ea30e64c21f4`. All four exact-head workflows completed successfully: [intelligence 51990869409](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51990869409), [watchdog 51990869378](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51990869378), [outcome 51990869370](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51990869370), [public regression 51990869471](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51990869471). Staged only; 25 local tests counted this session.
- Agent 04: independent public browser reload at 13:37:20 ET: 5/5 scores connected, 26 tracked, 2 live; visible five-sport filters. Predictions tab: 106 scheduled rows, 81 predictions, 25 unavailable/tied, generated 13:01:40 ET, stale UI at 13:37 ET (~36m). Example JMD–Pittsburgh 14:00 kickoff had archive confirmation 13:01:08 versus 13:00 cutoff, explicitly late. Daily Report noon MISSED, 14:00 and 17:00 scheduled; no backfill. UI version 3.3.13 TRACK ONLY. No change to public/private separation. Other UI functions not recertified.
- Agents 05–07: read the current [independent competition coordinator report](https://github.com/edubcnb-blip/quantnotpruvate/blob/model-competition-reports/research_state/model_competition/runs/2026-12-26T0200ET/coordinator_report_v1.0.md). Agent05 505 V4 runs examined, cache misses, original frozen Challenger bundle/hash/cutoff unavailable; read-only gate exit 2. Agent06 reproduced 1009/1009 archived Champion records to 1e-10 (not distinct games); 591 originals/418 locks, zero timely confirmed strict locks in pinned cohort. Diagnostic lock accuracy 184/277, log loss .588031, Brier .203615, ECE .042979, not a time-valid competition. Agent07 independent metrics agreed, 9 normalization tests passed, 0 qualifying paired games/blocks; no historical ROI or drawdown absent decision-time odds and settlement. Keep Champion; no refit or promotion. No redundant replay outside assigned window.
- Agent 08: exact recovered source register imported (82 unique IDs, 13 baseline Complete, 55 Open, 10 Partial, 4 Blocked) commit `86b48c2b383fda9f22a6b1bc2f89f9a1f820c4bd`, readback text equality verified: [register](../OPERATIONAL_PUNCH_OUT_REGISTER.md). Source labels are historical; not actual system uptime or newly certified completion. This dated evidence is separate from immutable source.

## Durable backend and production evidence

[Backend run 51986529645](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51986529645), [durable receipt](https://github.com/edubcnb-blip/quantnotpruvate/blob/main/research_state/backend_runs/2026-12-26/51986529645.1.json) at 13:01:57 ET reports successful collection, tests, push and remote byte verification; all six sources fresh at capture, 81 available outcome predictions / 106 rows, 53 ML pairs, 29/343 priced total rows (8.45%), zero props. Prior verified automatic free-only [run 51977509748](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51977509748) at 11:46:50 ET: ~75 minute gap; 13:01 run origin not independently attributed to Cloudflare cron. Independent current browser confirms public score and forecast views, not current Cloudflare deployment SHA/individual cron records; do not mislabel as fresh. Actual Cloudflare transport recovery had previously been verified post PR76; current release still pending.

## Task evidence overlay (not new certification)

Status per exact ID below: VERIFIED = current or explicitly referenced historical evidence sufficient for that narrow task; STAGED = implemented and tested, no live acceptance; PARTIAL = evidence insufficient for full completion; BLOCKED = missing required input; FAIL = observed acceptance failure; UNVERIFIED = not independently recertified this session. No credit for staged items. Baseline column preserved. Historical metrics do not imply current SLA.

| ID | Original label | Evidence status | Evidence / gap |
|---|---|---|---|
| 01.01 | Complete | VERIFIED | Prior PR76 automatic recovery receipt; transport restored at observed run |
| 01.02 | Complete | VERIFIED | 51977509748 historical real auto recovery |
| 01.03 | Open | STAGED | PR77; live stale at 13:37 |
| 01.04 | Open | STAGED | PR77; cooldown regression tests |
| 01.05 | Open | STAGED | PR77 due report trigger; individual T−60 gate unproven |
| 01.06 | Open | FAIL | 75m gap; no full 24h accepted cadence |
| 01.07 | Open | UNVERIFIED | No new acceptance evidence |
| 01.08 | Open | PARTIAL | Dated evidence; full observed scheduler scorecard pending |
| 02.01 | Complete | VERIFIED | Live 5/5 score feeds at 13:37 |
| 02.02 | Partial | PARTIAL | 53 recorded ML pairs; independent available-market denominator absent |
| 02.03 | Partial | PARTIAL | 29/343 total rows priced |
| 02.04 | Open | FAIL | 0 verified prop offers |
| 02.05 | Open | FAIL | 0 verified prop offers |
| 02.06 | Open | FAIL | 0 verified prop offers |
| 02.07 | Open | UNVERIFIED | No new acceptance evidence |
| 02.08 | Open | UNVERIFIED | No new acceptance evidence |
| 02.09 | Open | STAGED | PR78 cache identity matching |
| 02.10 | Open | PARTIAL | No added paid calls; existing free limits retained |
| 02.11 | Open | PARTIAL | Backend receipt metrics available; continuous gate unproven |
| 03.01 | Complete | VERIFIED | Backend receipt and 81 visible forecasts; competition replay |
| 03.02 | Complete | VERIFIED | Durable receipt push and byte readback |
| 03.03 | Open | FAIL | Example 13:01:08 confirmation vs 13:00 cutoff |
| 03.04 | Open | FAIL | 25 unavailable/tied; exclusion audit not complete |
| 03.05 | Open | STAGED | PR78 append-only shift evidence; exact identity retained |
| 03.06 | Open | UNVERIFIED | No new acceptance evidence |
| 03.07 | Open | UNVERIFIED | No new acceptance evidence |
| 03.08 | Open | UNVERIFIED | No new acceptance evidence |
| 03.09 | Open | STAGED | PR78 disputed grading preservation, no live certification |
| 03.10 | Partial | STAGED | PR78 preserves prior lock grade/history; independent live proof pending |
| 03.11 | Open | FAIL | Noon report MISSED |
| 04.01 | Complete | VERIFIED | Public browser reload |
| 04.02 | Complete | VERIFIED | 5/5 and two live |
| 04.03 | Open | FAIL | 13:01:40 snapshot marked stale at 13:37 |
| 04.04 | Open | UNVERIFIED | No new acceptance evidence |
| 04.05 | Open | UNVERIFIED | No new acceptance evidence |
| 04.06 | Open | UNVERIFIED | No new acceptance evidence |
| 04.07 | Open | UNVERIFIED | No new acceptance evidence |
| 04.08 | Open | UNVERIFIED | No new acceptance evidence |
| 04.09 | Open | UNVERIFIED | No new acceptance evidence |
| 04.10 | Open | UNVERIFIED | No new acceptance evidence |
| 04.11 | Partial | PARTIAL | Existing dashboard CI and PR78 CI, not full browser suite |
| 05.01 | Blocked | BLOCKED | Original frozen bundle missing |
| 05.02 | Blocked | BLOCKED | Original hash unavailable |
| 05.03 | Blocked | BLOCKED | Original cutoff unavailable |
| 05.04 | Open | BLOCKED | Original artifact/cache needed |
| 05.05 | Open | BLOCKED | Read-only gate exit 2 |
| 05.06 | Open | BLOCKED | Original frozen artifact unavailable |
| 05.07 | Open | BLOCKED | Frozen model/source lineage unavailable |
| 05.08 | Open | BLOCKED | Frozen training cutoff unavailable |
| 05.09 | Open | BLOCKED | No eligible Challenger predictions |
| 05.10 | Partial | PARTIAL | Existing independent coordinator report records blocker |
| 06.01 | Complete | VERIFIED | 1009/1009 frozen archived records reproduced |
| 06.02 | Complete | VERIFIED | Diagnostic accuracy baseline; not timely cohort |
| 06.03 | Open | PARTIAL | NBA archived degradation diagnostic; causal investigation pending |
| 06.04 | Open | PARTIAL | NHL archived degradation diagnostic; causal investigation pending |
| 06.05 | Open | PARTIAL | Diagnostic Brier .203615; strict timely absent |
| 06.06 | Open | PARTIAL | Diagnostic log loss .588031; strict timely absent |
| 06.07 | Open | PARTIAL | Diagnostic ECE .042979; strict timely absent |
| 06.08 | Open | BLOCKED | Historical decision-time prices/settlements absent |
| 06.09 | Open | UNVERIFIED | No new acceptance evidence |
| 06.10 | Partial | PARTIAL | Dated competition report verified; consecutive daily proof pending |
| 07.01 | Complete | VERIFIED | Preregistered independent protocol unchanged |
| 07.02 | Complete | VERIFIED | Independent numerical replay matches |
| 07.03 | Blocked | BLOCKED | Challenger gate exit 2 |
| 07.04 | Open | BLOCKED | 0 qualifying paired games |
| 07.05 | Open | BLOCKED | Decision-time odds/settlement missing |
| 07.06 | Open | BLOCKED | 0 paired blocks; no paired significance |
| 07.07 | Partial | PARTIAL | Coordinator report reconciled; longitudinal acceptance pending |
| 07.08 | Open | BLOCKED | No paired evidence |
| 07.09 | Open | BLOCKED | No qualifying comparison/promotion |
| 07.10 | Open | PARTIAL | Keep Champion/no promotion documented |
| 08.01 | Complete | VERIFIED | 82 IDs and eight role responsibilities persisted |
| 08.02 | Complete | VERIFIED | Existing automation 00:15/03:15 and separate competition 02:00; no full execution claim |
| 08.03 | Open | PARTIAL | Reused independent 05–07 reports, baseline no certification |
| 08.04 | Open | PARTIAL | Existing schedule; actual deadline acceptance pending |
| 08.05 | Partial | PARTIAL | Exact CI + independent browser; staged changes not deployed |
| 08.06 | Open | VERIFIED | 82 source rows persisted and readback exact; dated overlay |
| 08.07 | Open | PARTIAL | Evidence overlay, full longitudinal performance scorecard pending |
| 08.08 | Partial | PARTIAL | Register and backend durable evidence; acceptance receipt readback separate |
| 08.09 | Partial | PARTIAL | No paid provider calls this session; ongoing usage proof pending |
| 08.10 | Open | PARTIAL | Exact blocked inputs documented; escalation acceptance pending |
| 08.11 | Open | FAIL | Live stale forecast, missed report, late lock; Challenger gate blocked |

## Release gate and owner blockers

During existing 00:15 ET repair session, verify both exact PR heads, branch protection, CI and conflicts against then-current main, merge/deploy PR77 then PR78 only when safe, before 01:45. Confirm actual Cloudflare serving commit, scheduled check log and free-only backend run/receipt/served snapshot; verify 24h coverage and T−60 plus daily slots, not merely code tests. Keep issue #72 open. At 03:15 acceptance record actual evidence or explicit blocker. Owner intervention only if original frozen Challenger artifact/hash/cutoff cannot be retrieved from authorized storage, or actual merge/deploy auth/protection explicitly denies access; no paid provider subscription requested. Prospective game deadlines/24h coverage require observation. No ETA promise until gates pass.
