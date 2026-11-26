#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3.13}"
cd "$ROOT"
mkdir -p results
"$PYTHON_BIN" scripts/verify_manifest.py
"$PYTHON_BIN" tests/test_synthetic.py
"$PYTHON_BIN" tests/test_packaging.py
case "${1:-}" in
 --preflight) "$PYTHON_BIN" scripts/verify_ancestry.py; echo V1854D_PREFLIGHT_PASS_NO_PHYSICAL_REPLAY;;
 --smoke) "$PYTHON_BIN" scripts/run_audit.py --smoke;;
 --require-parent) "$PYTHON_BIN" scripts/run_audit.py --full; "$PYTHON_BIN" scripts/package_sendback.py;;
 *) echo 'Usage: bash scripts/run_on_server.sh --preflight | --smoke | --require-parent' >&2; exit 2;;
esac
