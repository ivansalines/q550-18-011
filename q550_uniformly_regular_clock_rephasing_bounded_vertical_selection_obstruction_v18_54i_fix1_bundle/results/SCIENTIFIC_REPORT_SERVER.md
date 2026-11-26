# Q550 — v18.54i: Uniformly Regular Clock Rephasing & Bounded-Vertical-Selection Obstruction Audit

**Decision:** `UNIFORMLY_C2_SMALL_CLOCKS_PRESERVE_BOUNDED_VERTICAL_OBSTRUCTION__C1_ONLY_CURVATURE_ESCAPE_IS_NOT_REGULAR__NO_UNIQUE_MATERIAL_CLOCK`

## Algebraic identity

For tau=Theta+f(q), source S=(E A + (grad f)^T DQ + u^T Hess(f) J)L_f; control g=(grad f)^T DQ N.
L_f is adapted so J L_f=I, d(tau)L_f=0, and J N=E N=0.
For a uniform bound ||grad f|| <= eps, ||Hess f|| <= eps and cap ||K||F <= M:
||S+gK||F >= max(0, ||EA L0|| - eps [||DQ L0||op + ||u|| + M ||DQ N||op]) for the authenticated xi model.
This is a pointwise, norm-dependent inequality, not an independent physical law.

## Data

- Authenticated physical nodes: 108, regular clock checks: 5292, bounded cap checks: 21168.
- Minimum baseline source: 3.33915132; minimum baseline clock rate: 1.67911847.
- Maximum nonlinear gradient FD error: 4.114e-08; covariance defect: 5.064e-16.
- Maximum v18.54h-r1 affine-source replay discrepancy: 0.000e+00.
## Counterexamples

Chirped f_epsilon=epsilon^2 sin((q_i-anchor_i)/epsilon) is C1-small but has O(1) Hessian.
A localized Gaussian quadratic bump is constructed from the genuine clock source at one anchor. At that node grad f=0, Hess f nonzero, clock source cancels locally with zero vertical K.
This counterexample DOES NOT furnish a uniformly C2-small family, material clock selection, or global cancellation.

## Limits

- Sampled-node bounds are not certified interval enclosures between nodes; the algebraic inequality holds at each state where its hypotheses hold.
- Uniform C2-small means global bounded gradient and Hessian of the user-defined f family; it is not an inference of a unique physical clock.
- Bounded correction uses the Euclidean Frobenius norm on the declared 5x5 vertical-control matrix.
- Curvature-engineered Gaussian bump is a constructed counterexample localized at one physical node; its gradient vanishes there but its Hessian does not tend to zero.
- Chirped clocks are C1-small but not uniformly C2-small; they are counterfactual diagnostics, not identified physical time observables.
- The external forcing phase is frozen in state variations as in authenticated parent; physical 11D trajectories are interpolated.
- No Jacobi or nonlinear IVPs are integrated in this audit; finite-horizon limits were already reconciled in parent h-r1.
- No global monotonicity certificate off the observed physical trajectories and no physical/material unique-clock certificate are claimed.
