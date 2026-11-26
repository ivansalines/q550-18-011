# Q550 — v18.54h-r1: Material-to-xi Clock-Gradient Reconciliation & Finite-Horizon Closure Audit

**Decision:** `MATERIAL_TO_XI_CLOCK_GRADIENT_RECONCILED__FINITE_HORIZON_VECTOR_CLOSURE_PASS__NO_UNIQUE_MATERIAL_CLOCK`

This is a corrective audit of the original v18.54h data. It does not re-integrate Jacobi or nonlinear trajectories.

## Verified calculus

`D_z(dq/dxi) = s D_z(V) + V tensor D_z(s), s=omega/x, D_z(s)=E A`.

Independent finite differences over 108 physical nodes: max Frobenius difference `2.928752e-10`.

Clock-coordinate covariance defect: `5.063829e-16`.

## Reused finite-vector checks

- `passive_identity`: old mean smallest-h vector error 5.774069e-06; corrected 5.774069e-06; corrected mean extrapolated error 6.12653e-09.
- `tilt_q1_p0p01`: old mean smallest-h vector error 0.01771828; corrected 9.405645e-06; corrected mean extrapolated error 6.107729e-09.
- `tilt_q1_m0p01`: old mean smallest-h vector error 0.01772123; corrected 9.491261e-06; corrected mean extrapolated error 6.145601e-09.
- `tilt_q5_p0p01`: old mean smallest-h vector error 5.738794e-05; corrected 1.920395e-05; corrected mean extrapolated error 5.682683e-09.

## Scientific limits

Preserved: monotonicity along the authenticated physical traces, original clock obstruction, rank-one for nonzero mixed tilt and its singular bounded correction under declared norms.
Recomputed: numeric mixed-clock source, compensation coefficients, finite-h closure and covariance using the xi gradient.
No model-independent material clock uniqueness is claimed.
