# Q550 v18.54i — NumPy Scalar Array Fix1 Patch

This is a **small, independently executable and non-destructive** fix for the original Q550 v18.54i server bundle.

The existing original bundle folder must be extracted alongside this patch folder. The patch authenticates all 16 original sources against the original SOURCE_MANIFEST, creates `q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle`, and leaves `q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_bundle` unchanged.

## Server command

```bash
cd /root/elab1/hysteresis
P=q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_numpy_scalar_fix1_patch_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$P/run_fix1.sh" --require-parent 2>&1 | tee v18_54i_fix1_server.log
```

Or use `--preflight` in place of `--require-parent` for a genuine one-node smoke test; note that applying the patch creates the fixed directory once and deliberately refuses to overwrite it on a second invocation. After the fixed directory exists, rerun directly with `bash q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle/scripts/run_on_server.sh --require-parent`.

## Scope

Two NumPy singleton-array conversions in `scripts/geometry_i.py`, plus an additional regression test in the launcher. No physical equation, input, or model computation changes.

Original full bundle SHA-256: `2ce44ac7453d777bd366f67eba7f23ed250710f1209ecd64c035f93068927c8b`.
Original SOURCE_MANIFEST SHA-256: `58d7f08916d598cb083d470a3504e129eacc2a6ab06a777bb96ae16fdb73f196`.
Original geometry SHA-256: `5ebc710e0710cdea68c481237520d9305f64049e55c7a9cf2edde08dc171b32d`.

The server sendback will be named `q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle_server_sendback.zip` and contains all audited sources, inputs, reports, figures, and SHA manifests.

## Checks

Run `bash q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle/scripts/run_on_server.sh --preflight` after the patch for independent smoke (does not recompute all physical nodes). This was tested from a fresh original ZIP extraction on Python 3.13 with SHA-verification and authenticated physical genealogy.
