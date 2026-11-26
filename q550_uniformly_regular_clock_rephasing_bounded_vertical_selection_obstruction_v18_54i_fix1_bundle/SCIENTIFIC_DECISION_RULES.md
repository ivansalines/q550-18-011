# Scientific decision rules

- **PASS lineage** only when v18.54h-r1's complete source and output manifests validate byte-for-byte; the nested chain through h, g, f, e, d and earlier ancestors is also authenticated.
- **PASS regular family** only if analytic gradients/Hessians satisfy global declared C² envelope and every evaluated node passes checks of the same bound, `JL=I`, `C L=0`, `C N=0`, and coordinate covariance.
- **PASS bounded selection obstruction** for the tested norm/cap only when each exact capped residual exceeds its conservative lower bound. For small eps fixed cap, source should remain nonzero.
- **PASS counterexample** only if Gaussian curvature bump cancels the source to numerical tolerance at one anchor with zero gradient/control but nonzero Hessian; it must be classified **non-uniform C²**.
- **PASS finite differences** require independent state-centered differentiation of `dot(tau)` for nonlinear families with local frozen phase, distinct from analytic `D_z dot(tau)`.
- Never infer interval-certified monotonicity or arbitrary nonlinear-clock uniqueness from finite node sampling. No new Jacobi/nonlinear physical integrations are permitted.
- Do not silently substitute the material-time velocity Jacobian for the xi gradient; preserve v18.54h-r1 correction and reference its exact archive digest.
