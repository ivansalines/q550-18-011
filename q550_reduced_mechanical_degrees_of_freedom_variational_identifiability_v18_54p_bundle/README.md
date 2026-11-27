# Q550 — v18.54p: Reduced Mechanical Degrees of Freedom & Variational Identifiability Audit

**Goal.** Determine which *reduced* second-order configuration chart is locally compatible with the authenticated 11D first-order system, and probe whether projected acceleration depends on hidden directions at fixed `(q,V)`.

The analysis uses exact model `J_q`, `J_V`, RHS and original authenticated trajectories; no new numerical orbit integration or clock fitting. Rank checks target `D(q,V)` (10×11), its nullspace, and the extended `D(q,V,clock)` (11×11). Clock is explicitly not promoted to a mechanical configuration degree of freedom. A finite-difference vertical test of projected acceleration is performed at **frozen forcing phase**, with three step sizes. No full time-dependent closure or Helmholtz inverse-Lagrangian solution is claimed.

## Run on server

```bash
cd /root/elab1/hysteresis
B=q550_reduced_mechanical_degrees_of_freedom_variational_identifiability_v18_54p_bundle
unzip -q "$B.zip"
set -euo pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight 2>&1 | tee v18_54p_preflight.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54p_server.log
```

Outputs: two CSVs, JSON report, scientific report, SHA-256 output manifest and sendback ZIP in `/root/elab1/hysteresis`.

## Decision boundary

The 11D phase/clock variable remains part of a **first-order state**. A rank-10 `(q,V)` observation map is consistent with 5 reduced configuration coordinates but cannot by itself establish a kinetic Lagrangian. Any nonzero vertical acceleration derivative is an obstruction to autonomous descent **under the frozen-phase test**, not proof of intrinsic irreversibility, memory, or lack of any variational formulation.
