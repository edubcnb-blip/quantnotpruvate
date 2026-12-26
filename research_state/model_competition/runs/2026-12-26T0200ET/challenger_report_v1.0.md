# Agent 05 — frozen Challenger artifact and eligibility audit v1.0
**2026-12-26, Eastern | Assignment:** recover the existing `adaptive_v4_shadow_1` bytes and provenance read-only; evaluate only a valid frozen artifact and the exact shared point-in-time cohort. No training, production change, deployment, wagering, paid API or Torch substitution.

**Decision: BLOCKED — original bundle and common paired evidence not recovered.** No weight-normalized score, no promotion recommendation.

## Independently verified changes since December 25
Pinned main `4201a09ce25c32c02836da9009df74cc0c6949b2`. Pinned public outcomes blob `c64203f0e66807cf16cd721eae1c5d0648061475` reports **83 incumbent v1.6_raw TRACK_ONLY forecasts**, generated 2026-12-26 03:53:26Z (Dec 25 10:53 PM EST), Champion SHA-256 `60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338`. The latest backend successful run is [51892983492](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51892983492) (job 160438512043; shadow generation 03:53:41Z). Both restores missed; no V4 selected forecasts.

| Backend run (UTC) | Job ID | V4 bundle | Research archive | Ledger rows | Paired | V4 selected |
|--|--:|--|--|--:|--:|--:|
| [51820401902](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51820401902) Dec25 17:16 | 160205770243 | MISS | MISS | 32 | 0 | 0 |
| [51854020796](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51854020796) Dec25 21:59 | 160313288271 | MISS | MISS | 34 | 0 | 0 |
| [51882185539](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51882185539) Dec26 02:12 | 160403887784 | MISS | MISS | 35 | 0 | 0 |
| [51892983492](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51892983492) Dec26 03:53 | 160438512043 | MISS | MISS | 35 | 0 | 0 |

Latest exact log (UTC):
- 03:52:58.4324085 — `Cache not found for input keys: omniquant-v4-inference-51892983492, omniquant-v4-trained-`
- 03:52:58.7536506 — `Cache not found for input keys: omniquant-v4-inference-archive-51892983492, omniquant-audit-archive-`
- 03:53:42.1983247 — `V4_SHADOW`, `production: UNCHANGED`, `production_selected: 0`, `ledger_rows: 35`.

| Sport | Backend graded incumbent rows | Genuine paired Challenger rows |
|---|---:|---:|
| NBA | 10 | 0 |
| NCAA basketball | 17 | 0 |
| NFL | 1 | 0 |
| NCAA football | 3 | 0 |
| NHL | 2 | 0 |
| Total | 33 | 0 |

These are distinct backend shadow-ledger counts, not the larger Champion archive, not a fresh model score, not evidence of matched odds. The 35 ledger rows include records outside the graded count.

## Existing artifact recovery and provenance checks
- Enumerated the full repository's 505 Actions runs across six pages. Seven V4 workflow runs located. Scheduled Dec 23 [51352033277](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51352033277) verify succeeded, but train job 158650409496 guard passed/skipped all checkout, restore, training, and cache save. Scheduled Dec 24 [51584482570](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51584482570) and Dec 25 [51782896554](https://github.com/edubcnb-blip/quantnotpruvate/actions/runs/51782896554) window-only green: verify and train skipped. Most recent gate log at 12:10:37Z Dec25 says “Outside approved overnight window; training deferred”. No subsequent scheduled V4 workflow observed in the run list.
- Four prior PR workflow runs (51465831517, 51381714957, 51379786082, 51208623959): `Real-cache training validation (temporary, no publishing)` succeeded but persistent train jobs were all skipped. Procedure writes `/tmp/v4-validation.joblib`, not an exported frozen bundle. None is usable.
- Repository-wide list reports **0 artifacts**, **0 releases**, recursive pinned tree `c2a4aab685ce09e397b462f056bd10ec8e876b5a` contains 195 entries, not truncated; `v4_models/bundle.joblib`, `v4_models/manifest.json`, `backend_state/v4_ledger.json` each returned HTTP404 on main. Bundle/manifest path checks also returned 404 on v4-gated-production-cutover, fix/v4-overnight-model-recovery, research/adaptive-v4-challenger-20261222, integration/overnight-challenger-comparison. All actual source evidence is recorded in adjacent JSON.
- Actual cache inventory GET is unsupported by the GitHub connector (HTTP400). The cache restore attempts prove misses for the requested keys, **not absence in every private backup/cache**. No new cache-saving or dispatch attempted.
- Main V4 source Git blob SHA-1 `7dc4d343023e8e502c81b6ace5c5150f3ee2d8a4`; research workflow blob SHA-1 `de6987a2660a714b1a23ec6d456800571b074535`. These identify source, not a trained bundle. Source declares `adaptive_v4_shadow_1`, records creation time and per-sport training_latest; no actual fitted bytes to verify source-cutoff bounds. Challenger SHA-256, training cutoff, trained UTC: **null**.

## Executed and results
Read-only GitHub connector queries: main/pinned file contents; recursive tree; six pages of Actions runs, job listings for all seven V4 runs and four backend runs, four full backend logs plus latest window log, repo artifacts/releases, cache listing (unsupported), and branch/path probes described above. No sports/provider call or code dispatch. No actual outcome replay performed (zero rows).
Local command (from work directory):
```bash
python -m py_compile dec26/agent05/check_frozen_challenger.py
python dec26/agent05/check_frozen_challenger.py \
  --bundle dec26/agent05/recovered/v4_models/bundle.joblib \
  --manifest dec26/agent05/recovered/v4_models/manifest.json \
  --ledger dec26/agent05/recovered/backend_state/v4_ledger.json \
  --evidence dec26/agent05/challenger_report_v1.0.json
```
Syntax check exit 0; one read-only gate execution exit 2 (expected): five blockers, 0 preliminary paired rows; report/log counts agree. No fitted model loaded, no refit, no repaired or synthesized history. Gate output recorded as `gate_output.json`. All six metric fields (log loss, Brier, ROI, accuracy, calibration, drawdown) remain null. No new minimum-sample progress.

## Next action and estimate
1. Recover **original existing** dated `omniquant-v4-trained-YYYY-MM-DD` cache or authentic private durable backup with provenance/immutable manifest, archived feature snapshots, timestamped original inference ledger. Read-only cache metadata and byte export are needed; present connector cannot inventory cache. 30–60 min **if** existing accessible material is identified; unavailable otherwise. No new training workaround.
2. Verify exact SHA-256 and independent pre-event training/source cutoff (including per-sport max source completion time), event/team/start identity and matching prediction/capture/quote times; then execute offline replay only on legitimate common eligible rows. 1–2h after complete source material, data-dependent.
3. Agent07 independently applies the pre-registered protocol and denominator/uncertainty gates (six metrics; no score unless all verified, sample threshold met). Owner approval still mandatory for promotion.

**No production, model, paid API or private betting data changes. No replay fabricated.**
