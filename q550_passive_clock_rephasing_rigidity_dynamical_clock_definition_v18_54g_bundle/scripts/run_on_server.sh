#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
case "${1:-}" in
  --require-parent|--smoke|'') ;;
  *) echo "Unexpected option: ${1:-}" >&2; exit 2;;
esac
"$PY" "$ROOT/scripts/verify_manifest.py"
"$PY" "$ROOT/tests/test_synthetic.py"
"$PY" "$ROOT/tests/test_packaging.py"
if [[ "${1:-}" == '--smoke' ]]; then
  "$PY" "$ROOT/scripts/run_audit.py" --smoke
  echo 'V1854G_PREFLIGHT_COMPLETE'
else
  "$PY" "$ROOT/scripts/run_audit.py"
  "$PY" "$ROOT/scripts/package_sendback.py"
  "$PY" "$ROOT/scripts/verify_manifest.py" --with-outputs
  echo 'V1854G_SERVER_SENDBACK_COMPLETE'
fi
