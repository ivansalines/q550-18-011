#!/usr/bin/env bash
set -euo pipefail
PATCH_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ORIGINAL="${Q550_V1854G_ROOT:-$(dirname "$PATCH_ROOT")/q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle}"
PY="${PYTHON_BIN:-python3.13}"
case "${1:-}" in
  ''|--require-parent|--preflight) ;;
  *) echo "Unexpected option: $1" >&2; exit 2;;
esac
printf 'RECOVERY_MODE_EXISTING_OUTPUTS_ONLY\n'
"$PY" "$PATCH_ROOT/scripts/verify_patch_manifest.py"
"$PY" "$PATCH_ROOT/tests/test_synthetic_recovery.py"
if [[ "${1:-}" == "--preflight" ]]; then
  echo "V1854G_FIX1_PREFLIGHT_COMPLETE"
  exit 0
fi
"$PY" "$PATCH_ROOT/scripts/recover_existing_results.py" --source "$ORIGINAL"

