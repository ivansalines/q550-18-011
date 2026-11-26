#!/usr/bin/env bash
set -euo pipefail
PATCH_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="$(cd -- "$PATCH_DIR/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
MODE="${1:---require-parent}"
case "$MODE" in --require-parent|--preflight|--smoke) ;; *) echo INVALID_MODE >&2; exit 2;; esac
"$PY" "$PATCH_DIR/apply_fix1.py" "$WORKSPACE"
FIXED=q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle
bash "$WORKSPACE/$FIXED/scripts/run_on_server.sh" "$MODE"
