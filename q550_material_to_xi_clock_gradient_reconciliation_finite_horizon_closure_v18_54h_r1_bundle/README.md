# Q550 — v18.54h-r1
## Material-to-ξ Clock-Gradient Reconciliation & Finite-Horizon Closure Audit

**Scope:** Correct the local source for mixed clocks of the original Q550 v18.54h. No new physical trajectory or linear Jacobi integrations. Existing 2,688 finite-rate vectors and the physical monotonicity record are reused unchanged from the authenticated parent h archive.

## Server

```bash
cd /root/elab1/hysteresis
B=q550_material_to_xi_clock_gradient_reconciliation_finite_horizon_closure_v18_54h_r1_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54h_r1_server.log
```

Optional `--preflight` verifies original h source/output manifests; `--smoke` authenticates the full ancestry and exercises one authentic node and four archived finite-rate variants. Full execution independently central-differences the corrected gradient at 108 nodes and recomputes 3,024 selection entries, 12,096 cap entries, 2,688 archived-vector comparisons and 168 extrapolations.

Expected return ZIP beside this directory:

`q550_material_to_xi_clock_gradient_reconciliation_finite_horizon_closure_v18_54h_r1_bundle_server_sendback.zip`

## Source genealogy

`inputs/v18_54h_authenticated_server_sendback.zip` is the **unaltered original** including the g, f, e, d, c, b, a, z and earlier authenticated archives. Both parent SHA-256 and every parent source/output file hash are checked before analysis. No historical archive is overwritten or modified.

## Outputs and limitations

`results/report.json`, `results/SCIENTIFIC_REPORT_SERVER.md`, seven CSV datasets, and three diagnostic PNGs. A failure to eliminate the finite h→0 plateau is reported as such, not hidden. Every row is constrained to the physical window (xi≤25.6). Clock-mixed states are counterfactual definitions and do not imply unique material time.
