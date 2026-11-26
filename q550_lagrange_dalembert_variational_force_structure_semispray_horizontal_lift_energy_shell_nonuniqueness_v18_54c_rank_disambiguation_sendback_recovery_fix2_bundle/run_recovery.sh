#!/usr/bin/env bash
set -euo pipefail
PATCH_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORIGINAL="$(dirname "$PATCH_ROOT")/q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_bundle"
PYTHON_BIN="${PYTHON_BIN:-python3.13}"
"$PYTHON_BIN" "$PATCH_ROOT/scripts/recover_existing_results.py" --original-root "$ORIGINAL"
