#!/usr/bin/env bash
# Read-only offline diagnostics against this checkout; no network calls or changes.
# Exit 2 indicates one or more evidence gates fail; output directory external to repo.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(git -C "$HERE" rev-parse --show-toplevel 2>/dev/null || true)"
if [ -z "$ROOT" ]; then
  echo "Run from a cloned operations-reports branch" >&2; exit 1
fi
OUT="${1:-$(mktemp -d)}"
mkdir -p "$OUT" || exit 1
STATUS=0
run() {
  local name="$1"; shift
  "$@" >"$OUT/$name.json"; rc=$?
  printf '%s exit=%s\n' "$name" "$rc"
  if [ "$rc" -eq 2 ] && [ "$STATUS" -eq 0 ]; then STATUS=2; elif [ "$rc" -ne 0 ] && [ "$rc" -ne 2 ]; then STATUS=1; fi
}
run locks python "$HERE/check_outcomes.py" --outcomes "$ROOT/public/outcome_predictions.json"
run connections python "$HERE/agent02/audit_connections.py" --repo-root "$ROOT" --as-of "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
run challenger python "$HERE/agent05/check_frozen_challenger.py" --bundle "$ROOT/v4_models/bundle.joblib" --manifest "$ROOT/v4_models/manifest.json" --ledger "$ROOT/backend_state/v4_ledger.json" --evidence "$HERE/challenger_report_v1.0.json"
# Replay requires the pinned archive's trusted dependencies (numpy, scikit-learn, joblib); no fitting.
run champion_replay python "$HERE/champion_replay.py" "$ROOT/models.zip" "$ROOT/public/outcome_predictions.json" "$ROOT/public/historical_results.json"
if [ -s "$OUT/champion_replay.json" ]; then
  run champion_error python "$HERE/agent06/error_diagnostic.py" "$OUT/champion_replay.json" "$ROOT/public/outcome_predictions.json"
fi
echo "Reports: $OUT. Exit=$STATUS (2=blocked evidence gates, 1=execution error)."
exit "$STATUS"
