# Mathematical protocol — Q550 v18.54h

Let `z=(z_10,theta)` denote the 11D model coordinates, `J=D_z q` (5×11), `E=D_z theta` (1×11), and `A=D_z rhs_11d` with the reconstructed external phase fixed under state variation. An admissible instantaneous lift obeys `JL=I_5`, `EL=0`. Let `N` be an orthonormal basis of `ker(J) ∩ ker(E)` (dimension five, verified by SVD).

For a *new clock definition* `tau=a theta+ beta·q`, `a>0`, its corresponding lift is `L_beta=L_0-E.T[(aE+beta J)L_0]/a`. The instantaneous source and controllable vertical row are

`S_beta=(a E A + beta DV)L_beta`

`G_beta=(a E A + beta DV)N`.

Because the original material `E A N≈0`, `G_beta = beta DVN`. The old clock source remains `S_0=E A L0 ≠0`. For epsilon=`||beta||` and `beta=epsilon u`, `u` fixed unit vector, the least Frobenius-norm correction that cancels `S_beta+G_beta K` is

`K_min= -G_beta.T S_beta / (G_beta G_beta.T)`

provided `G_beta !=0`. Under `||K||_F ≤ B`, the optimal residual is exactly

`r_B = max(0, ||S_beta||_F - B ||G_beta||_F)`.

For arbitrary unit u, the inequality

`||K_min||_F ≥ max(0, a ||EA L0|| - epsilon ||DV L0||)/(epsilon ||DV N||_F)`

holds, conditional on the model and declared Euclidean norm. Thus no uniformly bounded cancellation follows as epsilon→0 if `||EA L0||` stays positive and the uniform bounds hold throughout the physical window. This conclusion does not select a unique physical time convention.

For monotonicity along an authenticated (interpolated) physical trace:

`d tau/d xi = a omega/x + beta · (J rhs_11d)`.

A sufficient trace-wise criterion is `a omega/x > ||beta|| ||qdot||` throughout the sampled domain. A dense-grid check is a diagnostic, **not** a continuous interval enclosure and not a guarantee for perturbed trajectories.

Let `Phi(t+h,t)` be the 11D Jacobi fundamental matrix integrated using the instantaneous model generator `A(xi)` along an archived trajectory. Define

`Q=J(t+h) Phi L_beta(t)`

`L_h=Phi L_beta(t) Q^{-1}`

`R_h=[a E+beta J(t+h)] L_h/h`.

Compare the full 5-component vector `R_h` to `S_beta` and separately compare their norms. Integrate `Phi` at two tolerances, compare to original archived matrices at matching horizons, and fit `R_h` versus h on the four smallest horizons. The redefined clock and original clock must not be silently identified.
