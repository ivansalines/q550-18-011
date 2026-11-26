# Mathematical protocol (v18.54h-r1)

For the 11D physical clock state `z` with original passive clock component `Theta`, let `A=D_z F_xi`, `J=D_z q`, `s=omega/x>0`, `V=dq/dTheta` and `DQ=D_z(dq/dxi)`.

`dq/dxi = s V`, so the covariant state gradient is

`DQ = s*DV + outer(V, E*A)` where `DV=D_z V`, `E=[0,...,0,1]`.

For a genuinely new mixed clock `tau=Theta+beta*q` the physical rate gradient is `C_xi=E*A + beta*DQ`. The adapted lift satisfies `J*L=I`, `(E+beta*J)*L=0`; allowed vertical perturbations lie in `ker(J) cap ker(E)`. `C_xi*N` is the control row and `C_xi*L` is the uncompensated source. All sign and rank decisions are exact linear-algebra diagnostics in declared coordinates and norms.

For a passive coordinate transformation, push forward the original covector and include the moving Jacobian `dot J = DQ-J*A`; do not treat an artificially redefined clock as a passive relabeling.

For each parent archived finite Jacobi vector of the form

`(E+beta*J_1) * Phi_h * L_0 * inv(J_1*Phi_h*L_0) / h`,

retain the vector **unchanged** and replace only the old local comparison based on `DV` with the corrected `DQ` source. Fit the intercept over h=0.0005, 0.001, 0.002, 0.004 with polynomial order 2, and report both old and corrected errors. Never re-integrate the 84 original Jacobi IVPs.

Independently validate `DQ` by central differences of `J(z)*rhs_material_xi(z, frozen_phase, ...)` for each physical node with two independent state steps. The forcing phase stays frozen under state variations, as in parent h.

If the corrected mixed-clock errors do not tend towards zero as h→0, do not declare closure and preserve the remaining discrepancy.
