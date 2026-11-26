# Q550 v18.54h — Clock-Tilt Finite-Horizon Consistency & Bounded-Selection Audit

## Question

Does the g-series finite-horizon clock discrepancy converge to its **vector** infinitesimal source as the Jacobi horizon approaches zero, and can a state-mixed clock admit **uniformly bounded** vertical cancellation while its tilt approaches the original passive clock?

This is a **numerical tangent-model audit**, not a proof of a unique material connection or physical clock.

## Authentic genealogy

`inputs/v18_54g_authenticated_server_sendback.zip` is the exact Q550 v18.54g server sendback, including the authenticated v18.54f Fix1 → e → d → c → b → a → 53z ancestry. SHA-256 is pinned in `inputs_config.json` and `SOURCE_MANIFEST.json`. `scripts/parent_g.py` verifies g's complete source/output manifests and its ZIP CRC before reconstructing deeper genealogy. No external server path is required.

## Run on server

```bash
cd /root/elab1/hysteresis
B=q550_clock_tilt_finite_horizon_consistency_bounded_selection_v18_54h_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
  bash "$B/scripts/run_on_server.sh" --require-parent \
  2>&1 | tee v18_54h_server.log
```

A `--preflight` runs source checks, adversarial synthetic tests, and g manifest/CRC verification without a full reconstruction. `--smoke` reconstructs authentic ancestry and tests **one** physical node and two linear Jacobi IVPs; no complete output is emitted. The full run generates a reproducible sendback ZIP in `/root/elab1/hysteresis`:

`q550_clock_tilt_finite_horizon_consistency_bounded_selection_v18_54h_bundle_server_sendback.zip`

## Audit design

1. **Physical clock:** source `theta_dot=omega/x` (x=expit(z[8])>0) and configuration velocity `q_dot=J rhs_11d`; examine `theta_dot+beta.q_dot` over 129 trace samples in each of six cases.
2. **Conditional monotonicity:** a sufficient trace-wise bound is `|beta| < min(theta_dot/|q_dot|)`; this is not an estimate for arbitrary perturbed physical trajectories.
3. **Bounded vertical correction:** let `L=L0+N K`, `G=(E A + beta DV)N`, `s=(E A+beta DV)L0_tilt`. For a declared correction cap `||K||_F <= B`, the minimal achievable source norm is `max(0, ||s||-B ||G||)`; verify the g-theory `||K_min|| ~ const/|beta|` with epsilon down to 1e-4, two directions and both signs.
4. **Uniform direction bound:** derive a conservative lower bound valid for all beta orientations of fixed norm epsilon using the model's `DVN` operator norm. The implementation uses the Frobenius upper bound and is deliberately conservative.
5. **Finite Jacobi IVPs:** 42 authentic starts × 2 DOP853 tolerances = 84 new **linear** 11×11 fundamental-matrix IVPs; no new nonlinear physical IVPs. Eight horizons from 0.0005 to 0.07, each strictly within physical xi<=25.6. Four clock variants, at both solver tolerances, make 2,688 vector-level comparisons. Compare to the original v18.54e maps at four archived horizons, reporting differences rather than presuming identity.
6. **Extrapolation:** fit the vector-valued finite transport rate to a quadratic in h over the four smallest horizons and compare its extrapolated h→0 intercept with the analytically computed local source. A fitted asymptotic slope is a *diagnostic*, not evidence of an independent physical effect.

## Expected results

- Physical tilt selections: 3,024 rows
- Correction-cap comparisons: 12,096 rows
- Monotonicity samples: 774 rows
- Finite Jacobi comparisons: 2,688 rows
- Extrapolations: 168 rows
- Case summaries: 6 rows
- Report, three PNGs, source/output SHA-256 manifests, verified sendback

Everything inside `scripts`, `tests`, `inputs_config.json`, and the authenticated parent is part of the reproducible source genealogy. All comments, script messages and reports use English.
