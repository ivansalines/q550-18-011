# Q550 v18.54b — Preregistered scientific decision rules

1. **Authenticity**: fail on parent v18.54a ZIP checksum, CRC or SOURCE/OUTPUT manifest discrepancy. The 6 traces must have 8961 samples in 11D; recovered source must pass the pinned phase-source residual.
2. **Base metric rank**: report `rank(D)` (at most five), and positive eigenvalues of the explicitly extended `M` in each sampled state. Never call `D.T D` an invertible 11D kinetic metric.
3. **Conditional horizontal selection**: verify `J L=I`, `D L_C=0`, `E L_C=0`, positive definiteness, and `L_S.T M K=0`. Verify selected lift `L_S` matches `L_C` within `2e-9` under five declared `(tau,mu)` pairs. This certifies an orthogonal selection *given that phase-space metric*, not uniqueness under all physically conceivable connections.
4. **Analytic family**: require `||B_0(alpha)-alpha B_0(gen)||_F ≤2e-10` at all 6×61×9 nodes. Reconstruct α endpoints against stored v18.54a matrices at identical nodes with tolerance `1e-9`.
5. **Finite horizons**: preserve `B_h` vs `B_0(alpha)` error for h=0.07, 0.035, 0.0175, 0.00875 at 21 nodes and five α. A disagreement is a reported finite-h limitation, not automatically a physical branch transition. Do not infer continuous-time uniqueness from these finite-horizon tests.
6. **Gauge**: check covariance under physical 5D orthogonal rotations and consistent return to the same frame; do not use arbitrary 45D gauge transformations as material rotations.
7. **Optional alternate metric**: compare η=0 and η=0.5 connection-tilted positive state metrics. Any nonzero change of B0 highlights the dependency on an additional choice; it is not a model-derived physical torsion certificate.
8. **Science classification**: numerical completion and local consistency permit `KINETIC_PULLBACK_DEGENERATE__CONDITIONAL_SASAKI_HORIZONTAL_SELECTION__ZERO_LAG_LIFT_FAMILY_ATTRIBUTED__NO_UNIQUE_MATERIAL_CONNECTION`. If a required identity fails, the script must stop rather than silently relax thresholds.
9. **Scope**: no non-linear IVPs; formal clock after ξ=25.6; no unique material connection and no 11D material recurrence/holonomy.
