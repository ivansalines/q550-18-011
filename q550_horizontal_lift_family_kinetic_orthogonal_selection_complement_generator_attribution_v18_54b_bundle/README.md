# Q550 — v18.54b

**Horizontal-Lift Family, Kinetic-Orthogonal Selection & Complement Generator Attribution Audit**

This is an executable post-processing audit on the six authenticated Q550 11D trajectories retained inside the v18.54a server sendback. It does not re-integrate the nonlinear 11D equations. The original v18.54a ZIP is embedded byte-for-byte as `inputs/v18_54a_authenticated_server_sendback.zip` and authenticated by SHA-256 and both source/output manifests. Its embedded v18.53z/y/x/w/v/u/t ancestry remains intact.

## Scientific issue

A 5D configuration variation has infinitely many lifts to the 11D Q550 state because `Dq` has a six-dimensional kernel. The two historical lifts, **fixed Cartesian physical velocity** and **fixed generalized velocities**, have different complementary zero-lag generators. Their affine interpolation has an exactly affine zero-lag generator: this is a structural identity, not a discovered dynamical selection principle.

The kinetic energy fixes the Euclidean inner product on mass-normalized physical 5D velocities, but **does not by itself define a positive-definite norm on all 11 state variations**. The pullback `DV.T @ DV` has rank at most five. A declared *Sasaki-type local phase-space extension* on `(q,V,Theta)` is positive definite when the local change of state variables is invertible. Minimizing its norm for fixed `dq` selects the fixed-Cartesian-velocity lift (and fixed `dTheta`), but this conclusion is **conditional** on the selected state metric and phase convention. An optional alternate positive metric using a physical-data-dependent connection illustrates that nonuniqueness.

## Contents

- `scripts/lift_geometry.py` — all formulas for positive metric, vertical fiber, gauge test, affine lift, and optional connection tilt.
- `scripts/run_audit.py` — authentic phase/source replay, 61-node × 6-case zero-lag audit, dyadic finite-horizon polar checks, 5D gauge tests, reports.
- `scripts/plot_summary.py` — plots derived from the server CSV.
- `scripts/verify_ancestry.py` / `scripts/verify_manifest.py` — source and parent verification.
- `scripts/package_sendback.py` — safe sendback creation; ZIP root matches the bundle name.
- `tests/` — synthetic algebraic and packaging regressions.
- `inputs_config.json` — pinned ancestor SHA-256, grid, tolerances, dimensionality.
- `MATHEMATICAL_PROTOCOL.md`, `SCIENTIFIC_DECISION_RULES.md`, `ENVIRONMENT.md` — derivation and limitations.

## Server command

```bash
cd /root/elab1/hysteresis
B=q550_horizontal_lift_family_kinetic_orthogonal_selection_complement_generator_attribution_v18_54b_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
  bash "$B/scripts/run_on_server.sh" --require-parent \
  2>&1 | tee v18_54b_server.log
```

Before running the full audit, `--preflight` checks integrity and synthetic tests, while `--smoke` also processes one authenticated Q550 case on a reduced node set. Neither produces a server sendback. `--require-parent` performs the full analysis and packages `...v18_54b_bundle_server_sendback.zip` at the parent directory level. `results/` is created automatically.

## Expected full scope

- 6 authentic traces × 61 physical nodes × 9 values of α = **3294 analytic zero-lag rows**;
- 6 traces × 61 physical nodes = **366 kinetic state-metric tests** (each also checked under five `(τ, μ)` scalings);
- 6 traces × 61 nodes × 2 optional η choices = **732 alternative connection rows**;
- 6 traces × 4 finite horizons × 5 α choices = **120 finite-horizon summary rows** (21 nodes each).

All main runtime scripts, source configuration, parent input, manifests, reports, and optional diagnostic images are part of the sendback. No historical inputs from the user's server outside this bundle are required.

## Interpretation boundary

This audit can validate a **conditional kinetic-orthogonal lift**. It cannot conclude that the model uniquely fixes a material connection, and it does not demonstrate a full 11D return or holonomy. The formal clock continuation beyond ξ=25.6 remains an essential limitation. The optional η-family is deliberately a *sensitivity construction*, not a proposed physical law.
