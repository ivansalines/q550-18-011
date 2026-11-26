#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
mode="${1:---require-parent}"
case "$mode" in --require-parent|--preflight) ;; *) echo "Usage: $0 [--preflight|--require-parent]" >&2; exit 2 ;; esac
"$PY" "$ROOT/scripts/verify_manifest.py"
"$PY" "$ROOT/tests/test_synthetic.py"
if [[ "$mode" == '--preflight' ]]; then
 "$PY" "$ROOT/scripts/run_audit.py" --smoke
 echo 'V1854K_PREFLIGHT_COMPLETE'
else
 "$PY" "$ROOT/scripts/run_audit.py"
 "$PY" "$ROOT/scripts/package_sendback.py"
 "$PY" "$ROOT/scripts/verify_manifest.py" --with-outputs
 echo 'V1854K_SERVER_SENDBACK_COMPLETE'
fi
