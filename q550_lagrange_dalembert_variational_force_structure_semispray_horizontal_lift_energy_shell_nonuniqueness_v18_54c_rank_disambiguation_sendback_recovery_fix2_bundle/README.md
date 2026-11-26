# Q550 v18.54c — Fix2: rank-disambiguated recovery of existing results

This package repairs a **post-processing audit gate** in Fix1. The original numerical v18.54c audit completed six cases and wrote 366 physical-node rows, 2,196 lift rows and the 5×5 tensor NPZ. It first failed writing JSON because `numpy.int64` is not serializable. Fix1 then incorrectly compared `phase_space_sasaki_rank` with 5 and failed with `SYMPLECTIC_RANK_MISMATCH {11}`.

## The two different ranks

- `phase_space_sasaki_rank` in the original CSV is `matrix_rank(M)` of the **11×11 Sasaki-type state metric** `M`; it must equal **11** for all nodes and for `min_sasaki_rank` in all six cases.
- `canonical_symplectic_vertical_orthogonal_rank` is computed from the original `symplectic_vertical_nullity()` on canonical (q,p) 10D phase space: `rank(V.T @ Omega) = 5`; the vertical 5-plane is isotropic (`V.T @ Omega @ V = 0`).

The original v18.54c `run_audit.py` already computes the two objects separately. Fix1 accidentally conflated them in its CSV validation. Fix2 restores **both independent gates**, reexecutes the exact symplectic helper, and reports both ranks with their correct meanings. It does **not** lower scientific thresholds, alter the original source/manifests, or recalculate Q550 dynamics.

## Usage

From `/root/elab1/hysteresis`, with the original v18.54c directory containing its existing `results/*.csv` and `results/*.npz`:

```bash
P=q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_rank_disambiguation_sendback_recovery_fix2_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$P/run_recovery.sh" 2>&1 | tee v18_54c_fix2_recovery.log
```

The recovery verifies original source manifest, authenticated parent b, 366/2,196/6 CSV counts, 6×61×6 skew-symmetric 5×5 tensors and correspondence to CSV norms/times. It rejects incorrect ranks or bad tensors, generates only the missing report/figures, packages the original bundle sendback, and checks the final manifest and CRC. **Do not rerun `scripts/run_on_server.sh`**: that reruns the 2,196 comparisons unnecessarily.

## Expected diagnostic

`TWO_RANKS_VERIFIED Sasaki11D 11 symplectic_vertical 5`

## Scientific scope

These are dimensions/ranks of two distinct mathematical constructions. Their verification is an identity/consistency check, not a new physical uniqueness or material-holonomy certificate. The underlying clock is formally continued beyond xi=25.6.
