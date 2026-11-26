# Q550 — v18.54d Report-Key Sendback Recovery Fix1

## Cause

The six authenticated Q550 cases and the 312 Jacobi linear IVPs completed, and the original runner wrote all five CSV tables and one NPZ file. The final report attempted to read `numeric[].trace_model_dynamics_residual`, whereas the producer records the same model-vs-trace diagnostic as `trace_model_tangent_residual`. Hence `KeyError` after saving numerical results.

## Correct recovery

This recovery reconstructs **only** `report.json`, `SCIENTIFIC_REPORT_SERVER.md`, 7 PNG figures, and the sendback ZIP from existing files. It **never** reruns the 312 Jacobi IVPs or the nonlinear physical dynamics, and **never edits** original Python sources or numeric CSV/NPZ outputs. It checks original source SHA-256, authenticates the v18.54c parent genealogy, checks CSV row counts / keys, NPZ matrix shapes and finiteness, and verifies the six original data hashes remain unchanged. Packaging is handed to the original authenticated `scripts/package_sendback.py`.

**Important recoverability note:** the scalar `parent_54c_replay_max_spin_error` was only in memory and was not persisted before the crash. The original run verified it under its configured bound, but its precise value cannot be recovered from the saved six output files. The recovery writes JSON `null` for the unarchived scalar and an explicit status rather than manufacturing a number.

## On the server

```bash
cd /root/elab1/hysteresis
P=q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_report_key_sendback_recovery_fix1_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
  bash "$P/run_recovery.sh" 2>&1 | tee v18_54d_fix1_recovery.log
```

The original bundle must already be extracted with its numeric outputs present. Output ZIP:

`q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle_server_sendback.zip`

## Expected diagnostics

- `SOURCE_MANIFEST_PASS 15 files`
- `RECOVERY_ROWS_AND_MATRICES_PASS 2196 1872 36 366 48`
- `V1854D_REPORT_KEY_RECOVERED ...`
- `V1854D_ORIGINAL_NUMERIC_HASHES_UNCHANGED 6`
- `V1854D_SENDBACK_PACKAGE_PASS 15 output entries ...`
- `V1854D_RECOVERY_COMPLETE_AUTHENTIC`

The recovery preserves all model and interpretation limitations, including the distinction between trace-conditioned diagnostics and material selection / material holonomy.
