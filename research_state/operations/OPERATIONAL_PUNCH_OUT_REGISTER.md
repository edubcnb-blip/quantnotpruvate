# Register import and evidence control — 2026-12-26

**Status: DEGRADED; NOT CERTIFIED.** This is the recovered original 82-row punch-out list, with task IDs, descriptions, ownership, priorities, acceptance criteria and baseline labels preserved. The source baseline was dated December 26, 2026. Original labels are not a newly certified result. The original paragraph about not yet being committed is retained as historical provenance; this import supersedes that statement. No private challenge ledger, picks, credentials or private conversation links are included.

Verified source counts: 82 unique tasks, 13 Complete, 55 Open, 10 Partial, 4 Blocked. Agent 08 owns current evidence status, separate from these immutable source labels. Each dated review must link test/run/commit/output proof, mark PASS/FAIL/BLOCKED or explicitly unverified, and reopen regressions. Do not infer full certification from the source 13/82, passing CI, or a successful recovery alone.

## Evidence at import

- [Controlled intake and detailed eight-role evidence](OPERATIONAL_PUNCH_OUT_REGISTER_INTAKE.md) is preserved separately. Its SOURCE_ROWS_MISSING flag is superseded by this exact import, not by an operational certification.
- **01.01 / 01.02: historical verification supported.** [Automatic recovery](2026-12-26T1130ET/POST_DEPLOY_AUTOMATIC_RECOVERY.md), [run 51977509748](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51977509748), and [durable receipt](https://github.com/edubcnb-blip/quantnotpruvate/blob/main/research_state/backend_runs/2026-12-26/51977509748.1.json) support an actual free-only recovery and publication, not universal uptime.
- **01.03 / 01.04 / 01.05: staged, not production verified.** [PR #77](https://github.com/edubcnb-blip/quantnotpruvate/pull/77) and [watchdog CI](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51984206880), [dashboard CI](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51984206921) passed at intake. 25-minute preventive recovery, 30-minute cooldown and due-report detection are not proof of timely T−60 locks. At 17:30:55 UTC the watchdog called the ~44-minute snapshot healthy, yet the browser showed it stale a minute later. Test freshness, in-flight deduplication, expired cooldown and approaching deadlines separately before closing.
- **01.06 / 01.07 / 01.08: acceptance open.** Count expected 96 checks, actual check receipts, backend runs and remote publications separately; observe actual 24-hour coverage, verify a safe rollback, and persist the measured scorecard. Other roles map individual evidence from the intake; baseline labels remain provisional where not independently recertified.
- Priority execution remains Agent 01 first under the existing midnight–4 AM Eastern maintenance constraints. Agent 08 maintains evidence after each window, 05–07 remain separate frozen-model competition, not production mutations. Issue #72 remains open until its acceptance gates pass. No new automation or paid provider calls.

---

# OmniQuant — Master Operational Punch-Out List

**Objective\:** Bring all eight agents to verified operational status, eliminate recurring degradation and establish measurable accountability.

A task is only considered complete when it is executed, tested, verified and supported by persistent evidence.

**Priority levels\:** P0 = Critical · P1 = High · P2 = Improvement

## Agent 01 — Infrastructure &amp; Scheduling

**Current status: Partially operational**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 01.01 | Restore Cloudflare–GitHub connection | P0 | Complete |
| 01.02 | Verify automatic backend recovery | P0 | Complete |
| 01.03 | Eliminate forecast freshness gaps | P0 | Open |
| 01.04 | Correct recovery cooldown conflicts | P0 | Open |
| 01.05 | Implement deadline-aware scheduling | P0 | Open |
| 01.06 | Verify 24-hour uninterrupted execution | P1 | Open |
| 01.07 | Implement automatic rollback verification | P1 | Open |
| 01.08 | Persist daily infrastructure scorecard | P1 | Open |

**Operational acceptance\:** 96/96 scheduled daily checks accounted for, no unexplained missed executions, verified automatic recovery and timely forecast publication.

## Agent 02 — APIs &amp; Data Engineering

**Current status: Partially operational**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 02.01 | Restore all five sports score feeds | P0 | Complete |
| 02.02 | Restore reliable moneyline coverage | P0 | Partial |
| 02.03 | Restore totals pricing coverage | P0 | Partial |
| 02.04 | Restore NBA player props | P0 | Open |
| 02.05 | Restore NFL player props | P0 | Open |
| 02.06 | Restore NHL player props | P0 | Open |
| 02.07 | Verify secondary free data sources | P1 | Open |
| 02.08 | Automate API failover | P1 | Open |
| 02.09 | Validate event and player matching | P1 | Open |
| 02.10 | Optimize API quota consumption | P1 | Open |
| 02.11 | Persist API health and coverage metrics | P1 | Open |

**Operational acceptance\:** All five sports connected, at least 95% coverage of independently confirmed available moneyline and totals markets, verified eligible player props, automatic fallback and no unauthorized spending.

## Agent 03 — Champion Prediction Engine

**Current status: Partially operational**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 03.01 | Verify Champion v1.6\_raw execution | P0 | Complete |
| 03.02 | Verify persistent prediction storage | P0 | Complete |
| 03.03 | Correct one-hour pregame locks | P0 | Open |
| 03.04 | Resolve unavailable forecasts | P0 | Open |
| 03.05 | Correct event rescheduling and identity errors | P0 | Open |
| 03.06 | Verify four-hour and two-hour rechecks | P1 | Open |
| 03.07 | Validate full-game totals predictions | P1 | Open |
| 03.08 | Validate half-game predictions | P1 | Open |
| 03.09 | Automate results grading | P1 | Open |
| 03.10 | Preserve immutable historical predictions | P1 | Partial |
| 03.11 | Validate daily prediction reports | P1 | Open |

**Operational acceptance\:** Every scheduled game receives an eligible prediction or documented exclusion. All eligible locks are published on time, stored permanently and graded accurately.

## Agent 04 — Dashboard &amp; User Experience

**Current status: Partially operational**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 04.01 | Verify production dashboard accessibility | P0 | Complete |
| 04.02 | Verify live score display | P0 | Complete |
| 04.03 | Validate automatic prediction refresh | P0 | Open |
| 04.04 | Verify expandable game cards | P1 | Open |
| 04.05 | Verify actual versus projected pace | P1 | Open |
| 04.06 | Verify half-game and second-half tabs | P1 | Open |
| 04.07 | Verify player-prop display | P1 | Open |
| 04.08 | Verify historical results and date filters | P1 | Open |
| 04.09 | Validate mobile browser functionality | P1 | Open |
| 04.10 | Verify public/private data separation | P0 | Open |
| 04.11 | Automate browser regression testing | P1 | Partial |

**Operational acceptance\:** Every dashboard feature passes production browser testing, displayed data matches backend records, and private information remains protected.

## Agent 05 — Challenger Development &amp; Backtesting

**Current status: Blocked**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 05.01 | Recover original frozen Challenger model | P0 | Blocked |
| 05.02 | Recover original model hash | P0 | Blocked |
| 05.03 | Verify training data cutoff | P0 | Blocked |
| 05.04 | Restore model artifact storage | P0 | Open |
| 05.05 | Verify reproducible model execution | P0 | Open |
| 05.06 | Execute independent historical backtests | P1 | Open |
| 05.07 | Execute walk-forward validation | P1 | Open |
| 05.08 | Test for data leakage | P1 | Open |
| 05.09 | Calculate performance metrics by sport | P1 | Open |
| 05.10 | Publish daily evidence to Agent 07 | P1 | Partial |

**Operational acceptance\:** Original Challenger recovered, independently executable, reproducible and capable of generating comparable out-of-sample results.

If the original model cannot be recovered, developing a replacement requires separate authorization.

## Agent 06 — Champion Backtesting &amp; Improvement

**Current status: Replay passed; improvement work outstanding**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 06.01 | Verify Champion historical replay | P0 | Complete |
| 06.02 | Establish historical accuracy baseline | P0 | Complete |
| 06.03 | Diagnose NBA underperformance | P1 | Open |
| 06.04 | Diagnose NHL underperformance | P1 | Open |
| 06.05 | Calculate Brier score | P1 | Open |
| 06.06 | Calculate log loss | P1 | Open |
| 06.07 | Validate probability calibration | P1 | Open |
| 06.08 | Measure historical ROI using verified prices | P1 | Open |
| 06.09 | Analyze performance by confidence range | P2 | Open |
| 06.10 | Publish independent daily results | P1 | Partial |

**Operational acceptance\:** Reproducible daily evaluation, measurable performance by sport and documented improvement recommendations without unauthorized production model changes.

## Agent 07 — Independent Model Competition

**Current status: Blocked**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 07.01 | Establish independent competition protocol | P0 | Complete |
| 07.02 | Validate Champion evidence | P0 | Complete |
| 07.03 | Validate Challenger evidence | P0 | Blocked |
| 07.04 | Establish identical comparison datasets | P0 | Open |
| 07.05 | Verify matching event and odds timestamps | P0 | Open |
| 07.06 | Validate statistical significance | P1 | Open |
| 07.07 | Maintain cumulative competition scorecard | P1 | Partial |
| 07.08 | Identify superior model by sport | P1 | Open |
| 07.09 | Establish promotion and rollback evidence | P1 | Open |
| 07.10 | Submit independent promotion recommendation | P1 | Open |

### Model competition scoring

| Metric | Weight |
|--------|--------|
| Log loss | 25% |
| Brier score | 20% |
| ROI | 20% |
| Accuracy | 15% |
| Calibration | 10% |
| Drawdown | 10% |

**Operational acceptance\:** Both models independently evaluated under identical conditions, with statistically supported conclusions. No promotion without owner approval.

## Agent 08 — System Director &amp; Accountability

**Current status: Partially operational**

| ID | Required task | Priority | Status |
|--------|--------|--------|--------|
| 08.01 | Establish responsibilities for all agents | P0 | Complete |
| 08.02 | Correct overnight execution schedule | P0 | Complete |
| 08.03 | Eliminate duplicate agent investigations | P1 | Open |
| 08.04 | Enforce individual completion deadlines | P0 | Open |
| 08.05 | Verify every completed repair independently | P0 | Partial |
| 08.06 | Maintain master punch-out register | P1 | Open |
| 08.07 | Implement individual agent performance scoring | P1 | Open |
| 08.08 | Verify persistent reports and evidence | P0 | Partial |
| 08.09 | Enforce resource and API spending limits | P1 | Partial |
| 08.10 | Implement escalation for blocked tasks | P1 | Open |
| 08.11 | Certify full system operational readiness | P0 | Open |

**Operational acceptance\:** All eight roles accountable, no unsupported completion claims, no unexplained missed assignments and independently verified production readiness.

---

# Master completion tracker

Based on the latest available operational evidence\:

| Agent | Complete | Total | Completion |
|--------|--------|--------|--------|
| 01 — Infrastructure | 2 | 8 | 25.0% |
| 02 — APIs | 1 | 11 | 9.1% |
| 03 — Predictions | 2 | 11 | 18.2% |
| 04 — Dashboard | 2 | 11 | 18.2% |
| 05 — Challenger | 0 | 10 | 0% |
| 06 — Champion | 2 | 10 | 20.0% |
| 07 — Competition | 2 | 10 | 20.0% |
| 08 — Director | 2 | 11 | 18.2% |
| **Total** | **13** | **82** | **15.9%** |

Partial tasks receive no completion credit until fully verified.

# Execution order

| Phase | Agents | Objective |
|--------|--------|--------|
| 1 | 01, 02 | Stabilize infrastructure and data |
| 2 | 03 | Stabilize predictions and locks |
| 3 | 04 | Verify all production functionality |
| 4 | 05, 06 | Independent model testing |
| 5 | 07 | Model competition |
| 6 | 08 | Final operational certification |

## Mandatory agent reporting standard

Every agent must report\:

- Assigned, completed, remaining and blocked tasks.
- Actual code changes, tests and deployments.
- Measurable performance before and after repairs.
- Evidence links and persistent storage confirmation.
- Estimated completion time and any required owner action.

**Agent 08 must own this punch-out list and update it after every execution window.** Completed tasks that subsequently fail must be reopened.

The 15.9% figure measures completion against this newly defined punch-out list, not system uptime. The acceptance thresholds are proposed engineering targets. This list has not yet been committed to the repository or integrated into the scheduled execution instructions.