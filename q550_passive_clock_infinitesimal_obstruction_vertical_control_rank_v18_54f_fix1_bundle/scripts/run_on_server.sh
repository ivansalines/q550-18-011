#!/usr/bin/env bash
# Q550 v18.54f — robust package-relative launcher, even from another cwd.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON_BIN:-python3.13}"
case "${1:-}" in
  --require-parent|--smoke|"") ;;
  *) echo "Unsupported argument: ${1:-}" >&2;exit 2;;
esac
"$PY" "$ROOT/scripts/verify_manifest.py"
"$PY" "$ROOT/tests/test_synthetic.py"
"$PY" "$ROOT/tests/test_packaging.py"
if [[ "${1:-}" == "--smoke" ]];then
  "$PY" "$ROOT/scripts/run_audit.py" --smoke
  echo 'V1854F_PREFLIGHT_COMPLETE'
else
  "$PY" "$ROOT/scripts/run_audit.py"
  "$PY" "$ROOT/scripts/package_sendback.py"
  "$PY" "$ROOT/scripts/verify_manifest.py" --with-outputs
  echo 'V1854F_SERVER_SEND_BACK_COMPLETE'
fi
