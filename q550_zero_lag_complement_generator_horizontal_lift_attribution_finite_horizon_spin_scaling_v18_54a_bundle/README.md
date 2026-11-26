# Q550 — v18.54a
## Zero-Lag Complement Generator, Horizontal-Lift Attribution & Finite-Horizon Spin Scaling Audit

This is an authentic Q550 **trace-conditioned** audit of the infinitesimal complement generator arising from the v18.53z finite-lag 11D variational construction.

## Scientific intent

- Differentiate the configuration tangent map at exactly zero lag, using the historical physical 11D vector field and authenticated mass-normalized 5D embedding.
- Compare the analytic generator with 5D projected polar spin computed from the parent v18.53z finite-lag formula at six dyadic horizons.
- Test **both** right-inverse lifts: fixed Cartesian velocity and fixed generalized velocity.
- Determine whether the previous large finite-horizon rotations can be promoted to a nonzero infinitesimal generator; they cannot be so promoted without passing this test.
- Preserve the prior Q550 genealogy and report numerical, interpolation, and lift dependencies without claiming a unique material connection.

## Parentage

The parent **v18.53z server sendback ZIP** is included intact under `inputs/` and pinned by SHA-256 in `inputs_config.json`. Its 19-source and 9-output manifests are authenticated at runtime. The parent includes the earlier y → x → w → v → u → t genealogy. The historic source is not altered.

This audit imports the **original v18.53z** tangent equations, lift implementations, 11D trajectory reconstruction, and physical torque implementation. No substitute model is constructed.

## Requirements

Python 3.13 (or compatible Python 3), NumPy, SciPy, Matplotlib. `OPENBLAS_NUM_THREADS=1` recommended. Inputs are self-contained, not pulled from the internet or inferred from prior filenames.

## Server commands

```bash
cd /root/elab1/hysteresis
B=q550_zero_lag_complement_generator_horizontal_lift_attribution_finite_horizon_spin_scaling_v18_54a_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent \
    2>&1 | tee v18_54a_server.log
```

Other supported calls (without full scientific run):

```bash
PYTHON_BIN=python3.13 bash "$B/scripts/run_on_server.sh" --preflight
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --smoke
```

## Main result files

- `results/report.json`, `results/SCIENTIFIC_REPORT_SERVER.md`
- `results/zero_lag_lift_limit_summary.csv` (six physical histories × two lifts)
- `results/finite_horizon_spin_scaling.csv` (12 lift cases × six horizons)
- `results/pointwise_horizon_scaling.csv` (sample-level Frobenius norms)
- `results/zero_lag_and_finite_horizon_spin_matrices.npz` (actual 5×5 skew tensors, with original time grid)
- `results/authentic_phase_source_checks.csv`, `results/analytic_generator_covariance.csv`
- `results/zero_lag_spin_scaling_*.png`
- `OUTPUT_MANIFEST.json`, authenticated server sendback ZIP.

## Reproducibility notes

The `finite_lag_spin` function is the authenticated v18.53z midpoint frozen-Jacobian construction. It is a finite-lag diagnostic, not exact variational-flow integration. The external forcing phase is recovered from the archived source in exactly the way documented in v18.53z. There are **zero new nonlinear physical 11D IVPs**; all heavy computations are reserved for the user's server.

The source manifest covers scripts, protocols, and configuration; the large parent ZIP is checked independently against its pinned SHA-256 and nested manifests. The server output ZIP uses a matching root folder name and packages only after a complete report exists.
