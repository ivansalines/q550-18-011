#!/usr/bin/env bash
set -euo pipefail
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3.13}"
cd "$BASE"
"$PYTHON_BIN" scripts/verify_manifest.py
"$PYTHON_BIN" tests/test_synthetic.py
"$PYTHON_BIN" tests/test_packaging.py
"$PYTHON_BIN" scripts/verify_ancestry.py
if [[ "${1:-}" == "--preflight" ]]; then
  echo "PREFLIGHT_PASS__NO_PHYSICAL_REPLAY";exit 0
fi
if [[ "${1:-}" == "--smoke" ]]; then
  "$PYTHON_BIN" scripts/run_audit.py --smoke
  echo "SMOKE_PASS__NO_SENDBACK";exit 0
fi
if [[ "${1:-}" != "--require-parent" ]]; then
  echo 'Usage: bash scripts/run_on_server.sh --require-parent [--full] or --preflight/--smoke' >&2
  exit 2
fi
"$PYTHON_BIN" scripts/run_audit.py --full
"$PYTHON_BIN" scripts/package_sendback.py
