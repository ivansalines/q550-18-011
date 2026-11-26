#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORIGINAL_NAME=q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle
ORIGINAL="${Q550_ORIGINAL_BUNDLE:-$(cd "$HERE/.." && pwd)/$ORIGINAL_NAME}"
PYTHON_BIN="${PYTHON_BIN:-python3.13}"
if [[ ! -f "$ORIGINAL/SOURCE_MANIFEST.json" ]]; then
  echo "ORIGINAL_BUNDLE_NOT_FOUND: $ORIGINAL" >&2; exit 1
fi
printf 'RECOVERY_MODE_EXISTING_OUTPUTS_ONLY\n'
"$PYTHON_BIN" "$ORIGINAL/scripts/verify_manifest.py"
"$PYTHON_BIN" "$HERE/recover_existing_results.py" --bundle-root "$ORIGINAL"
"$PYTHON_BIN" "$ORIGINAL/scripts/package_sendback.py"
printf 'V1854D_RECOVERY_COMPLETE_AUTHENTIC\n'
