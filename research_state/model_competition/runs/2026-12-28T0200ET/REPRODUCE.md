# Reproduce Dec28 isolated evidence

Use the committed run directory (not main) and its manifest. All code is executable with Python; do not use it on production files. The public run directory is flat for the stable scorecard links. To reconstruct the exact local path layout used by the commands in the reports, from a separate scratch directory run:

```sh
python /path/to/run/stage_verified_evidence.py /path/to/run /path/to/new-workspace
cd /path/to/new-workspace
mkdir -p dec28/inputs dec27/agent06/inputs dec26/coordinator
```

Retrieve `models.zip`, `public/outcome_predictions.json` and `public/historical_results.json` at exact main commit 27fcd014fed067188635e8a7f5f2aa0bf30d09c6 (use base names in dec28/inputs; model archive stored at repository's models.zip). Verify byte lengths, SHA-256 and Git blob hashes in manifest before executing. Get the previous public outcome export at f22e7108a1f217966050b552fe39add1dd03bddf and store it in dec27/agent06/inputs/outcome_predictions.json. Previous immutable Dec27 replay and Dec26 quarantine report are on the prior competition-report history; verify report hashes before use. Read Champion report for dependency versions. Model replay requires numpy, pandas, joblib, scikit-learn. Feedback and fixed form use Python standard library.

The immutable v1 capture is pinned in Agent05 report; legacy v2 was an authorized user-owned capture and the raw input is intentionally not republished (grade/hash evidence only). For independent replay of the legacy grade the owner must supply that same capture bytes, SHA verified. The actual feedback 60-entry manifest provides commit, receipt and snapshot paths; use the pinned script's read-only cache fetch/verification flow, never fabricate publication log proof. The 40 seed entries remain intact. The exact actual as-of value is in feedback_asof.txt. Use a separate output path for any rerun; never overwrite published report or capture. No new training, deployment, production, ledger, wager or paid provider action. Even on a successful research rerun, both official scores remain null unless full pre-registered paired evidence and owner promotion gates are met.
