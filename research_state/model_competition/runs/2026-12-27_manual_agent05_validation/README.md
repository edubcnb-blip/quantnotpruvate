# Agent 05 manual revalidation — December 27, 2026 ET

**Verdict: Agent 05 availability audit runs and publishes; genuine frozen Challenger model execution remains BLOCKED.**
Original `adaptive_v4_shadow_1` artifact, immutable digest and training cutoff are unavailable. No authentic model replay, paired backtest or performance metric can be certified.

## Independent verification

- Automation's 02:00 ET run recorded completed at 02:07:36 ET; next run 02:00 ET December 28. The published 02:00 report is pinned at `8b0ed8a3f92b9f15a37ab2cf9128094929c77599`.
- Local script and evidence git blob IDs matched independently retrieved remote blobs: gate `26521179b66061c6bbfcb983aea6182eed6df061`, validator `bc13e21dab28153fc61666f5483bd4c37d621a0e`, evidence JSON `167b74e764e98bd5d3de3728cd55fd59ae74a422`. Original output both reproduced byte for byte. 41 evidence-consistency assertions pass; real gate exits 2, expected, five blockers. No model inference occurred.
- Direct read of backend job 160989961039 (run 52066105412) confirmed cache misses for both V4 model and archive, 61 incumbent ledger rows, zero paired results and zero V4 production selections. Fresh Actions artifacts inventory: zero; runs started since 07:00 UTC: zero as of query. Prior 16 backend restore failures remain the latest recorded fresh cohort. No genuine bundle found in accessible matching local project files. Remote cache inventory previously unsupported, not proof all backups are absent.
- Publication receipt confirms daily task 05.10 only. 05.01–05.09 remain blocked by original artifact/provenance and matched cohort. No certified competition score.

## Additional tests and non-model repair candidate

Original gate: 16/22 synthetic tests passed, 6 failed (boolean probability and outcome wrongly accepted; malformed event ID, evidence schema and pair count raise unstructured exceptions; missing evidence passes).
Candidate v1.1: 22/22 passed; actual missing-artifact gate output is unchanged byte for byte. Strict score always null; the positive fixture uses intentionally non-model bytes and only demonstrates a preliminary gate, never authentic provenance or replay. Candidate does not deserialize or train a model. It rejects wrong-typed IDs, bool probabilities/outcomes and malformed/missing evidence. Candidate is report-only and not wired to production or the scheduled automation.

Reproduction from this directory:
```bash
python test_gate.py check_frozen_challenger_v1_1.py ../2026-12-27T0200ET/challenger_report_v1.0.json
python test_gate.py ../2026-12-27T0200ET/check_frozen_challenger.py ../2026-12-27T0200ET/challenger_report_v1.0.json
```

The second command intentionally exits 1 because the original gate fails six tests.

Next dependency: retrieve the original immutable dated model bundle, trusted original digest, fit/cutoff and per-component source provenance and authorized matching research archive. Then replay only eligible paired chronological events, verify market timestamps, assess leakage and per-sport metrics independently via Agent 07. Remain on Champion v1.6_raw. No production changes, model training, paid provider calls, private ledger access, wagers or promotion.
