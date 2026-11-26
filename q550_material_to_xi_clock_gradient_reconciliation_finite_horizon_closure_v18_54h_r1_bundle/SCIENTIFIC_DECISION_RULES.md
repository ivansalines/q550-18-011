# Scientific decision rules

- **Source authenticity:** exact SHA of parent v18.54h and all nested source/output manifests must pass; do not select another local similarly named archive.
- **No new dynamics:** only existing finite-rate vectors; no fresh Jacobi or nonlinear IVPs.
- **Independent calculus:** central differences of the true physical xi RHS must agree with `s*DV+V⊗E*A`, max Frobenius error under `2e-6` for the two declared perturbation steps; report actual maxima.
- **Clock constraints:** require `J L=I`, `(E+beta J)L=0`; rank and correction norms conditional on declared Euclidean metric.
- **Parent replay:** old material-velocity gradient source norms must match parent h source norms within `2e-7` at 3024 original selection entries.
- **Finite-horizon closure:** compare entire archived five-component vector with corrected local source. Report smallest-h residual, quadratically extrapolated h→0 intercept, and apparent log slope. Do not substitute norm error for vector error.
- **Conservative decision:** closure only when q1 positive tilt mean corrected smallest-h error <20% of its original value AND corrected mean zero-h extrapolation error <2e-4; otherwise classify unresolved residual. Numerical thresholds are operational diagnostics, not universal physics.
- **Historical preservation:** original h monotonicity, parent Jacobi vectors and parent archive SHA remain intact, as do original h figures and numerical reports.
- **No universality claim:** no unique material time, global monotonicity, material holonomy, full state closure or model-independent physical obstruction is certified.
