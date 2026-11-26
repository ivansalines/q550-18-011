#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd -- "$HERE/.." && pwd)"
FIXED=q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_fix1_bundle
PY="${PYTHON_BIN:-python3.13}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
mode="${1:---require-parent}"
case "$mode" in --require-parent|--preflight|--smoke) ;; *) echo 'Expected --require-parent, --preflight or --smoke' >&2; exit 2 ;; esac
"$PY" "$HERE/apply_fix1.py"
"$PY" "$ROOT/$FIXED/scripts/verify_manifest.py"
"$PY" "$ROOT/$FIXED/tests/test_numpy_scalar_fix1.py"
bash "$ROOT/$FIXED/scripts/run_on_server.sh" "$mode"
