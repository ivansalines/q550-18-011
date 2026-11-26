# Q550 v18.54j — Mathematical protocol

For the original xi-clock, let S_0=(EA)L_0. The exact scalar clock tau=Theta+f(q) has local source (assuming EAE^T=0, as certified by the parent):

S_f = S_0 + (grad f)^T (D_z dot(q))L_0 + dot(q)^T Hess(f).

The vertical-control row remains (grad f)^T D_z dot(q) N. No new physical material clock law is introduced by redefining tau.

The Gaussian quadratic local clock is

f_w(q) = (1/2) (q-q*)^T H* (q-q*) exp(-||q-q*||^2/w^2),

with H* symmetric and H* dot(q*)=-S_0(q*) (the exact previous v18.54i construction). Then grad f_w(q*)=0, Hess f_w(q*)=H* and S_f(q*)=0. For w shrinking, the gradient is O(w), while the anchor Hessian remains H*. Each f_w is C-infinity, but the family does not converge to zero in C2.

Physical trajectory samples use cubic interpolation of authenticated Q550 11D histories with external drive phase reconstructed from the parent. The anchor xi window is ±0.5 at 801 points by default. Relative source ratio r=||S_f||/||S_0|| and connected persistence width around anchor for r<=0.1 and r<=0.5 are diagnostic thresholds, not invariant laws.

Finite stitched-clock model: f(q)=sum_j alpha_j f_j(q), with each f_j a scalar Gaussian curvature bump anchored at a genuine reference-case trajectory point. Solve a declared ridge least-squares problem on training nodes, then assess independent holdout nodes. Scale alpha along its ray to enforce a conservative *sampled* positive clock rate. Fit success on a finite family does not imply a global positive-clock selection or nonexistence theorem.

Source norms, Hessian operator norms and amplitudes are relative to the declared Euclidean 5D physical coordinates. Continuous interval bounds are not constructed. All results must retain distinction between exact algebraic cancellations, sampled numerical persistence, and material physical inference.
