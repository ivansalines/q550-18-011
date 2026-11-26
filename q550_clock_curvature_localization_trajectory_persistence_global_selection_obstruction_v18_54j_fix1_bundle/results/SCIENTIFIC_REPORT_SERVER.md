# Q550 — v18.54j: Clock-Curvature Localization, Trajectory Persistence & Global-Selection Obstruction Audit

**Decision**: `LOCAL_CURVATURE_CANCELLATION_TRAJECTORY_PERSISTENCE_AND_STITCHING_FAMILY_DIAGNOSTIC__NO_GLOBAL_MATERIAL_CLOCK_SELECTION_CERTIFICATE`

## Mechanism

The exact scalar Gaussian clock f_w(q) satisfies grad f_w(q*)=0, H_f(q*)=H*, with H* chosen to cancel the v18.54i source at q*.
It is smooth for each w, but H_f(q*) does not tend to zero as w tends to zero. This is a C1-small, NOT uniformly C2-small construction.

## Physical-window sample protocol

- 401 interpolated nodes around the genuine Q550 anchor original__shared at xi=14.471, plus six-case transfer and 18 historical nodes per case.
- No nonlinear/Jacobi IVPs are recomputed. Both the near-anchor interpolation and external phase are inherited and authenticated.

## Scientific exclusions

- Local cancellation at an anchor is not evidence of persistent cancellation along the trajectory.
- A finite multi-bump least-squares fit cannot prove a global selection theorem or global nonexistence.
- Successful pointwise or samplewise clock monotonicity is not an interval or full-state certificate.

## Width summary

| Gaussian width w | Connected xi width with ratio ≤0.1 | Connected xi width with ratio ≤0.5 | Min clock rate |
|---:|---:|---:|---:|
| 0.2 | 0.05 | 0.125 | 1.678808 |
| 0.1 | 0.025 | 0.06 | 1.678905 |
| 0.05 | 0.01 | 0.03 | 1.678936 |
| 0.02 | 0.005 | 0.01 | 1.678936 |
| 0.008 | 0 | 0.005 | 1.678936 |

## Fit and holdout

| Centers | w | Train RMS ratio | Holdout RMS ratio | Min clock rate |
|---:|---:|---:|---:|---:|
| 1 | 0.03 | 1 | 1 | 1.67894 |
| 1 | 0.06 | 1 | 1 | 1.67894 |
| 1 | 0.12 | 0.999984 | 0.999961 | 1.67894 |
| 3 | 0.03 | 0.98939 | 1.00476 | 1.67894 |
| 3 | 0.06 | 0.992078 | 1.00555 | 1.67894 |
| 3 | 0.12 | 0.995272 | 1.00397 | 1.67893 |
| 5 | 0.03 | 0.98939 | 1.00476 | 1.67894 |
| 5 | 0.06 | 0.992077 | 1.00554 | 1.67894 |
| 5 | 0.12 | 0.220085 | 0.222634 | 1.67823 |
| 9 | 0.03 | 0.98939 | 1.00476 | 1.67894 |
| 9 | 0.06 | 0.438028 | 0.443819 | 1.6785 |
| 9 | 0.12 | 0.0515259 | 0.04626 | 1.67828 |

All tables are auditable from the included scripts and CSVs; numerical data are diagnostics, not a constitutive law.
