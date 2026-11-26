# Q550 v18.54e — Physical-Window Covariant Jacobi Defect, Passive-Clock Constraint & Initial-Plane Selection Audit

This is a **full executable scientific server bundle**, incorporating the *authenticated v18.54d server sendback* as a byte-for-byte historical parent. It includes the historical executable lineage down to the original physical Q550 source. It does not merely collect CSVs or figures.

## Operational purpose

Evaluate whether a restricted family of initially clock-compatible horizontal planes remains both Jacobi-flow compatible and passive-clock compatible **in the physical-source window only**, using a kinetic 5+5+1 state frame and explicit coordinate-pullback checks. Compare the conditioned Pareto fronts and their sensitivity to justified, declared frame scales. Do not infer a unique material connection or holonomy from a numerical minimum.

## Run on the Q550 server

```bash
cd /root/elab1/hysteresis
B=q550_physical_window_covariant_jacobi_defect_passive_clock_constraint_initial_plane_selection_v18_54e_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight 2>&1 | tee v18_54e_preflight.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --smoke 2>&1 | tee v18_54e_smoke.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54e_server.log
```

The `--require-parent` mode creates `q550_physical_window_covariant_jacobi_defect_passive_clock_constraint_initial_plane_selection_v18_54e_bundle_server_sendback.zip` adjacent to the extracted root. Its parent ZIP is unmodified. Run `--preflight` to authenticate without solving the new Jacobi problems; `--smoke` solves a reduced physical case. The complete run solves **168 linear Jacobi IVPs**, not a new nonlinear state orbit.

## Design and expected output

- Six authenticated historical Q550 traces, two seeds and three kappa0 rules.
- Physical local v18.54d matrices restricted to `13.05 <= xi <= 25.6`.
- Seven new physical starting times per trace, at four horizons (all endpoints `< 25.6`).
- Six native lift baselines plus three affine 2-lift families on seven predefined alpha values = **27 candidate labels** per sample.
- Two objectives: transported Jacobi vertical defect rate in the declared physical kinetic frame, and the passive-clock leakage of the exactly flow-induced right inverse.
- 5 conditioned metrics: one canonical unit scaling, four sensitivity cases with adjusted velocity or clock scale.
- Small-clock correction at final time measured as a change of selected plane, not as exact flow conservation.
- Full covariance check under a nonorthogonal passive 11D coordinate change with consistent metric pullback.
- Replay of 24 physical-window points in the v18.54d original report.
- Complete, real outputs in `results/`: eight CSV tables, one 11D NPZ, three PNG plots, `report.json`, `SCIENTIFIC_REPORT_SERVER.md`, and `OUTPUT_MANIFEST.json`.

## Source and reproducibility

Historical parent SHA-256 is pinned in `inputs_config.json`. `SOURCE_MANIFEST.json` hashes source files, scripts, tests, metadata, and the unmodified parent archive; server packaging verifies row counts, hashes all output artifacts, writes `OUTPUT_MANIFEST.json`, and CRC-verifies the resulting sendback ZIP.

Requirements: Python 3.13, numpy, scipy, matplotlib. For reproducible linear algebra use `OPENBLAS_NUM_THREADS=1`.

See `MATHEMATICAL_PROTOCOL.md`, `SCIENTIFIC_DECISION_RULES.md`, `ENVIRONMENT.md`, and `scripts/` for the complete model-facing workflow. Source code, scientific comments and documentation are in English.
