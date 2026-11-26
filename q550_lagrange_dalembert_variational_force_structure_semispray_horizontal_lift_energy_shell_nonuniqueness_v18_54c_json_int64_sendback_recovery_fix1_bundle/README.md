# Q550 — v18.54c JSON NumPy-int64 sendback recovery (Fix1)

The original full analysis completed all six authenticated trajectories and wrote its three CSVs plus the 5D generator NPZ. It failed writing `results/report.json`, because `numpy.int64` cannot be serialized by Python's default JSON encoder. The failing source field is `canonical_symplectic_vertical_orthogonal_rank`, calculated by NumPy.

This repair **does not change original scripts, source manifest or scientific data**, and **does not repeat the 2,196 lift comparisons**. It validates SHA-256 manifests, ancestry, CSV sizes, saved generator tensor norms, phase-space rank, and finite data; rebuilds only the missing report and plots from already-written CSVs; then uses the original packaging script to create an authenticated ZIP.

## Run on the existing Q550 server

```bash
cd /root/elab1/hysteresis
P=q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_json_int64_sendback_recovery_fix1_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$P/run_recovery.sh" 2>&1 | tee v18_54c_json_int64_fix1_recovery.log
```

The expected output is `q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_bundle_server_sendback.zip` in `/root/elab1/hysteresis`.

**Prerequisite:** Existing `results/variational_force_balance.csv`, `variational_lift_comparison.csv`, `variational_case_summary.csv`, and `variational_lift_generators_5d.npz` must exist after the failed execution. If any file is missing or inconsistent, recovery refuses to report success. Run the already extracted source package only if the result files are missing, after applying a separate, manifest-consistent source fix.

The previously failed run and original script remain useful provenance. This fix is a separately versioned tool, not a silent rewrite of the original experiment.
