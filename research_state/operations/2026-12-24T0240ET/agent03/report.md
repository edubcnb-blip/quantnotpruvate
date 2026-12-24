# Agent 03 — Champion forecast, identity and T-60 lock integrity

**DEGRADED** | pinned main 1c9d986fff715e17eef1cff4d78d87ed61ed24cd | source outcome_predictions.json and backend run 51523642285.

Independent check: 37 upcoming, 534 original and 407 locked rows, all matching v1.6_raw model SHA-256 60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338, finite paired probabilities, sum 1, correct predicted side, unique identity within each group. 37 RESEARCH_FORECAST: NBA13 NFL6 NHL11 NCAAF7.

407/407 lock observations by recorded cutoff, 402 current T-60 and 5 legacy T-30; 406/407 observed by actual T-60. **0 on-time confirmations, 113 explicitly late, 294 missing, 45 after event start.** Actual delay 1.10–328.51min (median 49.4). Source pick_locks.py classifies ON_TIME only when confirmation <=cutoff, and sets locked when now >=cutoff; effectively exact time. Pre-cutoff candidate capture and after-cutoff confirmation are distinct; do not infer retrospective changes solely from delayed confirmation. Existing pre-collection finalization ran successfully 01:07:34 ET and published commit 9a480da; nonetheless scheduler gap was 5h57m.

Published original 349/495 (70.51%), locked 276/401 (68.83%) on unequal graded cohorts; no conclusion about improvement. Production_certified=false and calibrated=false; training lineage not certified.

P0: immutable candidate hash/stamp + effective cutoff versus actual confirmation + delay (no backdate); independent provider-free finalization with missed-run watchdog; 1–3h plus one day live observation. P1: strict event/team identity and final-grade provenance 1–2h. Agent08's independently executed check_outcomes.py reproduces the snapshot counts, expects exit 2 on failed gates. No production edits or paid calls by Agent03.
