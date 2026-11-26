# Q550 — v18.54c

**Lagrange–d'Alembert Variational Force Structure, Semispray Horizontal Lift & Energy-Shell Nonuniqueness Audit**

## Aim

After v18.54b demonstrated that a declared Sasaki-type phase-space metric selects the fixed-Cartesian-velocity lift *conditionally*, v18.54c asks what is determined by the **historical equations themselves**.

The historical physical mass-normalized configuration has five coordinates. The 11D state comprises a local chart for `(q,V,Theta)`. The original 11D force includes potential, drive-phase coupling, radial/x damping and a nonpotential x-activity. We must use a **forced Lagrange–d'Alembert** description, not pretend the full dynamics follows an autonomous conservative Euler–Lagrange action.

The audit authenticates the six historical Q550 trajectories from the **unaltered** v18.54b sendback embedded under `inputs/`; that ZIP includes v18.54a and all preceding executable ancestry. No new nonlinear 11D integration is needed.

## Tests

1. Reconstruct physical 5D acceleration directly from the historic 11D RHS, independently of the explicit 5D force formula.
2. Verify the forced Lagrange–d'Alembert identity `a = -grad_q(U+W) - D V + F_active`, and a power/work balance including the external phase rate.
3. Verify numerically that `partial a / partial V = -D`, with `D` symmetric and positive-semidefinite. Identify the nonpotential q5–r1 cross-force curl.
4. Derive the conventional **semispray** lift at frozen physical time and external phase, `delta V = 1/2 (partial a / partial V) delta q`, and compare its complementary infinitesimal generator to the historical Cartesian, generalized and Sasaki lifts.
5. Show why canonical symplectic vertical orthogonality does not uniquely select a horizontal complement, and why energy-shell tangency alone leaves different admissible lifts.
6. Confirm passive frame covariance and exact replay of the v18.54a/b generalized zero-lag tensor.

## Files

- `scripts/variational_geometry.py`: explicit mass-normalized acceleration, potential gradients, Rayleigh matrix, force curl, energy work and lift formulas.
- `scripts/run_audit.py`: authenticated six-case audit, nodes, alternative lifts, CSV/NPZ, reports.
- `scripts/plot_summary.py`: diagnostic figures from generated CSVs.
- `scripts/verify_manifest.py`, `scripts/verify_ancestry.py`: source and parent validation.
- `scripts/package_sendback.py`: safe ZIP packaging and output manifest.
- `tests/test_synthetic.py`, `tests/test_packaging.py`: preflight regressions.
- `MATHEMATICAL_PROTOCOL.md`, `SCIENTIFIC_DECISION_RULES.md`, `ENVIRONMENT.md`: mathematical and operational contract.

## Server execution

```bash
cd /root/elab1/hysteresis
B=q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
bash "$B/scripts/run_on_server.sh" --require-parent \
  2>&1 | tee v18_54c_server.log
```

`--preflight` verifies source, parent and synthetic tests; `--smoke` also processes three authenticated source nodes **per case**, but emits no scientific sendback. `--require-parent` processes all **6×61=366** nodes and **2,196** lift comparisons and creates a matching `...v18_54c_bundle_server_sendback.zip` in the server working directory.

No external server NPZ path is required. The nested source chain is never modified. The authentic replay uses the historical trace-conditioned external driving phase reconstructed from the archived 10D source, not a newly inferred independent driver.

## Interpretation boundary

The canonical physical velocity metric, the Lagrange–d'Alembert work accounting, and a semispray connection are mathematically meaningful but **different questions**. A connection naturally constructed from the physical acceleration does not prove that the physical system uniquely fixes all complementary-frame transport. Energy-shell tangency is a diagnostic only in this driven, dissipative model, not an asserted physical conservation law. The clock continues formally beyond `xi=25.6`; no material return or unique material holonomy is claimed.
