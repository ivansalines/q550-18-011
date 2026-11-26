# Q550 — v18.54j: Clock-Curvature Localization, Trajectory Persistence & Global-Selection Obstruction Audit

This is an executable, genealogically authenticated Q550 research audit. All scripts, comments, scientific protocols and generated report references are in English. Run on the user's Python 3.13 server. Results remain separate from this distribution.

## Server command

```bash
cd /root/elab1/hysteresis
B=q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54j_server.log
```

`--preflight` runs tests and a minimal authentic Q550 audit, without producing full result files. The full run builds six CSV tables, three figures, report.json, SCIENTIFIC_REPORT_SERVER.md, OUTPUT_MANIFEST.json and `...v18_54j_bundle_server_sendback.zip` in the parent directory.

## Scientific objective

The v18.54i single-anchor Gaussian curvature clock cancels the local passive-clock source at physical `original__shared`, xi=14.471, but has non-small Hessian. Test whether the cancellation persists on a physical trajectory segment, whether localized clocks transfer to five other trajectories, and whether stitched scalar bumps can improve persistence without losing sampled clock monotonicity. Measure holdout performance independently of fit points. Do not infer global material-clock uniqueness/nonexistence.

## Parent

`inputs/v18_54i_fix1_authenticated_server_sendback.zip` is the unmodified v18.54i Fix1 server sendback with its authenticated nested h-r1 ancestor, source scripts, and output manifests. The SHA-256 expectation is declared in `inputs_config.json` and `SOURCE_MANIFEST.json`. If the parent is missing or changed, stop.

## Controls

- All scientific nodes in xi <= 25.6; no formal-clock continuation.
- Only authenticated Q550 physical trajectories are interpolated; no new nonlinear or Jacobi integrations.
- Source, gradient, Hessian and clock rates use the parent h-r1 xi conventions.
- Exact Gaussian derivatives and independent finite differences are tested.
- Stitched fits use ridge-regularized train nodes and independent holdout nodes, with sampled monotonicity scaling.
- Source and result SHA-256 manifests, CRC, documented CLI, and isolated-package tests.
