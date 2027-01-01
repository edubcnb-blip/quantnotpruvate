#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
M=$(python -c 'import json;print(json.load(open("agent05_form_manifest.json"))["model_sha256"])')
O=$(python -c 'import json;print(json.load(open("../coordinator/pins.json"))["files"][0]["sha256"])')
F=$(python -c 'import json;print(json.load(open("../coordinator/pins.json"))["files"][1]["sha256"])')
C=$(python -c 'import json;print(json.load(open("../coordinator/pins.json"))["main"])')
test "$M" = "$(sha256sum agent05_form_challenger.py | cut -d' ' -f1)"
# No real private ledger is referenced; local explicitly missing paths used for gate.
set +e
python check_frozen_challenger.py --bundle recovered/v4_models/bundle.joblib --manifest recovered/v4_models/manifest.json --ledger recovered/backend_state/v4_ledger.json --evidence ../../dec31/agent05/challenger_report_v1.0.json >gate_output.json
GATE=$?
set -e
echo "$GATE" > gate_exit.txt
test "$GATE" = 2
python -m unittest discover -s . -p 'test_agent05_form_challenger.py' -v >fixed_form_tests.txt 2>&1
python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 "$M" --outcomes-sha256 "$O" --finals-sha256 "$F" >fixed_form_diagnostic_v1.0.json
python agent05_form_challenger.py ../inputs/outcome_predictions.json ../inputs/historical_results.json --model-sha256 "$M" --outcomes-sha256 "$O" --finals-sha256 "$F" >inputs/fixed_form_repeat.json
cmp fixed_form_diagnostic_v1.0.json inputs/fixed_form_repeat.json
python agent05_prospective_capture.py test >prospective_tests.txt 2>&1
python agent05_prospective_capture.py grade --capture capture_20261227T172756Z.json --capture-sha256 efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1 --finals ../inputs/historical_results.json --finals-sha256 "$F" --source-commit "$C" --output prospective_v1_grade_v1.0.json
python agent05_prospective_capture.py grade --capture inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json --capture-sha256 24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015 --finals ../inputs/historical_results.json --finals-sha256 "$F" --source-commit "$C" --output legacy_v2_grade_v1.0.json
python OmniQuant_Matchup_Feature_Audit.py --self-test >matchup_tests.txt 2>&1
python OmniQuant_Matchup_Feature_Audit.py --outcomes ../inputs/outcome_predictions.json --history ../inputs/historical_results.json --output matchup_diagnostic_v1.0.json >matchup_summary.json
python -m py_compile agent05_form_challenger.py agent05_prospective_capture.py check_frozen_challenger.py OmniQuant_Matchup_Feature_Audit.py
