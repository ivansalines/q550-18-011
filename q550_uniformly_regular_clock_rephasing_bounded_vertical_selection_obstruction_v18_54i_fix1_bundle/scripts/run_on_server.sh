#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
mode="${1:---require-parent}"
case "$mode" in --require-parent|--smoke|--preflight) ;; *) echo 'INVALID_ARGUMENT' >&2;exit 2;; esac
"$PY" "$ROOT/scripts/verify_manifest.py"
"$PY" "$ROOT/tests/test_synthetic.py"
"$PY" "$ROOT/tests/test_numpy_scalar_regression.py"
"$PY" "$ROOT/tests/test_packaging.py"
if [[ "$mode" == '--preflight' || "$mode" == '--smoke' ]]; then
  "$PY" "$ROOT/scripts/run_audit.py" --smoke
  echo V1854I_PREFLIGHT_PASS
else
  "$PY" "$ROOT/scripts/run_audit.py" --require-parent
  "$PY" "$ROOT/scripts/package_sendback.py"
  "$PY" "$ROOT/scripts/verify_manifest.py" --with-outputs
  echo V1854I_SERVER_SENDBACK_COMPLETE
fi
