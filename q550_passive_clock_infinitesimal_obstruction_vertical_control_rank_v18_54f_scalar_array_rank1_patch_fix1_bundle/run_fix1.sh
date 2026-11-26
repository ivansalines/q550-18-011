#!/usr/bin/env bash
# Q550 v18.54f Fix1: preserve original source hashes and fix only copied code.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BASE="$(cd -- "$ROOT/.." && pwd)/q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_bundle"
FIXED="$(cd -- "$ROOT/.." && pwd)/q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_fix1_bundle"
PY="${PYTHON_BIN:-python3.13}"
case "${1:---require-parent}" in
  --smoke|--require-parent) ;;
  *) echo "Only --smoke and --require-parent are supported" >&2; exit 2;;
esac
"$PY" "$ROOT/scripts/verify_fix1.py"
"$PY" "$BASE/scripts/verify_manifest.py"
"$PY" "$ROOT/scripts/apply_fix1.py"
"$PY" "$FIXED/scripts/verify_manifest.py"
exec bash "$FIXED/scripts/run_on_server.sh" "${1:---require-parent}"
