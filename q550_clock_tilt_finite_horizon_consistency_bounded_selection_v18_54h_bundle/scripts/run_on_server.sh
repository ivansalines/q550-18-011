#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
case "${1:---require-parent}" in --require-parent|--smoke|--preflight) ;; *) echo "Invalid option: $1" >&2; exit 2;; esac
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
"$PY" "$ROOT/scripts/verify_manifest.py"
"$PY" "$ROOT/tests/test_synthetic.py"
"$PY" "$ROOT/tests/test_packaging.py"
case "${1:---require-parent}" in
 --preflight) "$PY" "$ROOT/scripts/run_audit.py" --preflight;;
 --smoke) "$PY" "$ROOT/scripts/run_audit.py" --smoke;;
 *) "$PY" "$ROOT/scripts/run_audit.py"
    "$PY" "$ROOT/scripts/package_sendback.py"
    "$PY" "$ROOT/scripts/verify_manifest.py" --with-outputs
    echo 'V1854H_SERVER_SENDBACK_COMPLETE';;
esac
