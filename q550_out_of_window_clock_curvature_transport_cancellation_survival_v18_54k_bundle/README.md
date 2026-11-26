# Q550 — v18.54k: Out-of-Window Clock-Curvature Transport & Cancellation Survival Audit

This bundle transports **frozen** v18.54j counterfactual clock constructions across the authenticated Q550 physical xi domain and six inherited cases. No coefficients are fitted after leaving the parent v18.54j fit window. No new nonlinear or Jacobi IVPs are integrated.

## Parentage

The authenticated v18.54i fix1 server sendback is embedded unchanged as `inputs/v18_54i_fix1_authenticated_server_sendback.zip` (v18.54j's exact parent). The scripts `parent_i.py`, `trajectory_j.py`, `clock_j.py`, `clock_curvature_i.py`, and `geometry_i_verified.py` are functional continuations of v18.54j fix1. The fitted frozen nine-center coefficients come from the included v18.54j result CSV, not a re-fit. `SOURCE_MANIFEST.json` lists all source hashes.

Original supplied v18.54j fix1 sendback: `q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_fix1_bundle_server_sendback(2).zip`.

## Protocol

- Single bump: original anchor xi = 14.471 with width w=0.2 and exact parent cancellation Hessian.
- Stitched family: the original nine physical centers across xi=14.271..14.671, width w=0.12, with original trained and clock-scale-adjusted weights.
- Verify source hashes, synthetic curvature identity, original v18.54j sampled clock residual/rate replay.
- Evaluate the frozen clocks on the inherited physical xi support [13.05,25.6], comparing the six cases and the region outside the fit window ±0.2; no retuning.
- Record samplewise ratios, effective clock rates, Euclidean q distance to anchor, connected cancellation intervals for source-ratio thresholds 0.1, 0.5, 1.
- Preserve sampled monotonicity and finite-grid limitations; do not infer a global constitutive or unique material clock.

## Execution on the user's server

```bash
cd /root/elab1/hysteresis
B=q550_out_of_window_clock_curvature_transport_cancellation_survival_v18_54k_bundle
unzip -q "$B.zip"
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight 2>&1 | tee v18_54k_preflight.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54k_server.log
```

The sendback is created next to the extracted root folder with suffix `_server_sendback.zip` and includes script sources, numerical results, reports, and hashed manifests; the large inherited parent is referenced by digest, not duplicated in the sendback.

## Interpretation

A success at a distant xi sample is an observation along an already interpolated physical trajectory, not a certificate between observations. Source cancellation thresholds are relative source-norm criteria. The baseline can vary along the trajectory. Distinguish local anchor tuning, in-window holdout, and genuine out-of-window/frozen cross-case transfer.
