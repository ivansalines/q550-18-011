# Q550 — v18.54j NumPy Scalar Fix1

The authentic v18.54j calculation is stopped on the initial anchor, **before any scientific result file is generated**, by the NumPy 2 refusal of `float()` on an `(1,1)` array: `float(E@A@E.T)`.

This fix uses `.item()` and **does not change the matrix expression or threshold**. It copies the authenticated original extracted directory to `q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_fix1_bundle` and patches only `scripts/trajectory_j.py`. It adds a change log, original source manifest snapshot, and scalar regression test. Source manifest is regenerated and verified (21 files); the 95 MB authenticated ancestor is preserved byte-for-byte. The original bundle is untouched.

## Run on research server

```bash
cd /root/elab1/hysteresis
P=q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_numpy_scalar_fix1_patch_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$P/run_fix1.sh" --require-parent \
  2>&1 | tee v18_54j_fix1_server.log
```

For preflight without computing all physical rows, use `--preflight` in place of `--require-parent`.

Expected result if complete: `q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_fix1_bundle_server_sendback.zip` under `/root/elab1/hysteresis`.

The 18-file original source manifest is authenticated before patching; Fix1 has 21 source files. The full scientific run is on the server; preflight and reduced-resolution full-path verification were performed locally.
