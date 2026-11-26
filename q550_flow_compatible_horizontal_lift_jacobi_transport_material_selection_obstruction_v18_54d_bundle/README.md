# Q550 — v18.54d

**Flow-Compatible Horizontal Lift, Jacobi Transport & Material-Selection Obstruction Audit**

This audit follows v18.54c using its authenticated server sendback as an immutable parent. It distinguishes a locally defined 5D→11D horizontal lift from a lift carried along the **actual linearized 11D Q550 flow**. It performs *no new nonlinear 11D trajectory integrations*; all six physical trajectories come from the authenticated genealogy.

## How to run on the server

From `/root/elab1/hysteresis`:

```bash
B=q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent \
  2>&1 | tee v18_54d_server.log
```

The output archive will be created alongside the extracted root folder:
`q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle_server_sendback.zip`.

For a quick non-scientific software test: `bash "$B/scripts/run_on_server.sh" --preflight` or `--smoke` (one historical case, two nodes, two horizons). Never cite smoke results as complete.

## What is tested

- Six declared lifts: Cartesian-velocity-fixed, generalized-velocity-fixed, Sasaki, semispray, energy-shell minimal, and a declared energy-shell tilted lift.
- Local Jacobi vertical obstruction `(I-LJ)(A L - dL/dxi)` along the archived 11D flow, using an explicit model-derived time derivative of `L`.
- Independent *trace-conditioned* local obstruction, because the archived interpolation need not solve the ODE exactly at every non-knot point.
- Finite-horizon vertical obstruction from a **DOP853 integration of the 11×11 variational fundamental matrix** on the archived physical trace; frozen-midpoint propagator retained only as a diagnostic.
- The exact flow-induced right-inverse at the destination, and whether it violates the passive material-clock convention.
- Passive orthogonal changes of the 11D state basis. These are frame-coherence tests, **not a physical rotational symmetry claim**.
- Continuity as the horizon shrinks; condition numbers of projected transported bases; differences between the selected horizontal planes.

## Scope

These are *trace-conditioned compatibility tests*. The forcing phase is reconstructed from previously archived bivector data and frozen under state variations. The v18.54c model is forced and damped; this analysis does not posit a conservative material connection. The notion of vertical error depends on a declared lift, configuration projection, and chosen 11D coordinates. Even an exactly flow-compatible lift depends on its initial datum and can fail the passive-clock constraint.

The formal Q550 clock beyond `xi = 25.6` is a model continuation, not an independently observed physical return. No full-state closure or material holonomy is claimed.

## Key files

- `scripts/flow_geometry.py`: geometry, local obstruction, finite Jacobi solver, covariance test.
- `scripts/run_audit.py`: parent verification, trace replay, 2196 local and 1872 finite diagnostic rows.
- `scripts/package_sendback.py`: full provenance packaging, CRC and SHA-256 output verification.
- `tests/`: fixed-sign, right-inverse, gauge, and packaging synthetic tests.
- `MATHEMATICAL_PROTOCOL.md`, `SCIENTIFIC_DECISION_RULES.md`: preregistered formulas, checks and limitations.
- `inputs/v18_54c_authenticated_server_sendback.zip`: SHA-256-checked historical parent including its executable ancestry.
