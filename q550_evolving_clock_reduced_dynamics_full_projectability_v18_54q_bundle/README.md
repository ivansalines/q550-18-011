# Q550 — v18.54q Evolving-Clock Reduced Dynamics & Full Projectability Audit

This bundle reuses authenticated Q550 ancestry from v18.54i fix1 as recovered in v18.54p; the real nonlinear 11D RHS, physical q/V Jacobians, and six physical cases are unchanged.

**Purpose.** Distinguish fixed-external-phase reduced projectability from a chosen clock-coupled off-orbit phase convention, and decompose genuine on-orbit acceleration variations into frozen-phase and phase-variation terms.

**Method:** 24 states (six physical cases times four xi sites), three finite-difference scales, no new IVPs or fitted coefficients. Clock-rate denominator is read from authenticated RHS. The chain-rule residual is measured. Four additional phase-control sites per case check the nonautonomous phase reconstruction.

**Scope:** Not an autonomous 10D closure proof, global reduction, or Lagrangian certification. A prescribed phase variation tied to an off-orbit clock perturbation is a counterfactual and is *not* automatically the physical way to perturb the system.

Run:

```bash
cd /root/elab1/hysteresis
B=q550_evolving_clock_reduced_dynamics_full_projectability_v18_54q_bundle
unzip -q "$B.zip"
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight 2>&1 | tee v18_54q_preflight.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54q_server.log
```

Outputs: `evolving_clock_vertical_projectability.csv`, `evolving_clock_on_orbit_decomposition.csv`, `evolving_clock_phase_controls.csv`, `report.json`, `SCIENTIFIC_REPORT_SERVER.md`, OUTPUT_MANIFEST.json, and full-name ZIP sendback.
