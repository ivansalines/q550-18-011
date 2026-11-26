# Q550 v18.54c — Mathematical protocol

## 1. Physical variables and literal force split

Use mass-normalized Cartesian coordinates

\[ q=(r_1\cos\theta_1,r_1\sin\theta_1,r_2\cos\theta_2,r_2\sin\theta_2,\sqrt{m_x}x), \quad V=dq/dt.\]

Let `e_ri` be radial unit vectors; `e_ti` are their 90-degree rotations. The external drive phase `phi(t)` is **held fixed when differentiating with respect to state**. Define

\[\Delta=\theta_1+\theta_2-\phi_0-\phi(t).\]

The history's scalar potentials (up to constants) are

\[U(r)=r^2-0.8r^3+0.2r^4+\frac{e_{reserve}^2}{2r^2}, \quad V_b(x)=-B\log[x(1-x)].\]

Use `W=κ x r1 r2 cos(Δ)`. The exact historical 5D acceleration can be decomposed as

\[\ddot q=-\nabla_q(U(r_1)+U(r_2)+V_b(x)+W)-D(q)V+F_{active},\]

where

\[D=\operatorname{diag}(\gamma_\rho e_{r1}e_{r1}^{\top},\gamma_\rho e_{r2}e_{r2}^{\top},\gamma_x/m_x),\]

\[F_{active,5}=\frac{r_1r_2}{\sqrt{m_x}}(\mu_x\sin\Delta+\kappa\cos\Delta),\quad F_{active,1:4}=0.\]

This is a **forced** Lagrange–d'Alembert account for the existing RHS. The active x-force is not the gradient of W. The cross-coordinate force curl, in physical q5 and radial r1 directions (at fixed V and drive phase), is

\[\partial_{q_5}F_{r1}-\partial_{r1}F_5=-\frac{r_2}{\sqrt{m_x}}(\kappa\cos\Delta+\mu_x\sin\Delta).\]

Nonzero cross curl rules out a single scalar potential for the full force at generic frozen phase. Dissipation also prevents interpreting the model as closed conservative mechanics.

## 2. Energy-work accounting

For `E=|V|²/2+U(r1)+U(r2)+V_b(x)+W`, define `rdot_i=V_i dot e_ri`, `xdot=V5/sqrt(mx)`. The exact instantaneous identity is

\[\dot E = -\gamma_\rho(\dot r_1^2+\dot r_2^2)-\gamma_x\dot x^2+\dot x r_1r_2(\mu_x\sin\Delta+\kappa\cos\Delta)+\kappa x r_1r_2\sin\Delta\,\dot\phi.\]

The historical xi-clock satisfies `d/dt=(omega/x)d/dxi`. The trace-conditioned recovered phase spline supplies `dot(phi)`. This identity is **accounting from the same equations**, not a separate energy conservation certificate.

## 3. Canonical geometry and limits of vertical selection

The five-dimensional Legendre map for the flat physical kinetic energy is `p=V`. The canonical two-form `omega=sum_i dq_i wedge dp_i` is nondegenerate on 10D phase space, but its five-dimensional vertical fibers are Lagrangian: they are isotropic, and their symplectic orthogonal is **the same vertical subspace**. Therefore symplectic orthogonality to the fiber cannot define a unique horizontal lift `L` with `J L = I5`.

## 4. Semispray-derived candidate

Write the historical forced second-order dynamics in physical Cartesian coordinates and physical time as `qddot=F(q,V,phi(t))`. The standard semispray-induced nonlinear connection has

\[N^i{}_j=-\tfrac12\partial F^i/\partial V^j,\quad \delta V=-N\delta q=\tfrac12 (\partial F/\partial V)\delta q.\]

This defines a **particular convention** when the physical time, Cartesian mass coordinates and frozen drive-phase condition are fixed. Here the explicit force gives

\[\partial_VF=-D=-D^\top\quad\Rightarrow\quad P_e\,\operatorname{skew}[(\omega/x)\,\delta V/\delta q]P_e=0.\]

The semispray lift can differ from the historical fixed-Cartesian-V lift even though both have zero complementary **spin**. Zero spin is not a proof of zero velocity variation, material torsion-free transport or unique horizontal selection.

## 5. Energy-shell examples are deliberately nonunique

For a variation with frozen drive phase, `delta E = grad_q E dot delta q + V dot delta V`. Since `V` is nonzero on the authenticated nodes, the minimal-Euclidean-velocity-change energy-shell solution is

\[\delta V_0=-\frac{V}{|V|^2}(\nabla_qE\cdot\delta q).\]

For a declared 5D skew matrix `Gamma` constructed from configuration and acceleration and `P_e=I-ee^T`, another energy-shell solution is

\[\delta V_\eta=\delta V_0+\eta P_e\Gamma\delta q.\]

Both preserve `delta E=0`, and both satisfy `J L=I5` and fixed passive phase. They can give different complementary spins. **Energy-shell tangency is not a physical conservation condition for the actual driven/dissipative motion**; these lifts are counterexamples to a naive uniqueness inference.

## 6. Tensorial and authenticity checks

The parent b is SHA-256 pinned and source/output-manifest authenticated; it further pins a/z/y/x/w/v/u/t. Use the same 61 source times, reproduce the parent generalized B0 matrices, compare the 11D RHS projected physical acceleration with the explicit force, and compare numeric velocity derivatives and cross force curl with the analytic expressions.

A passive common 5D frame rotation sends `(V,J,D,F_V,B0)` to correctly transformed tensors; it is a *coordinate identification*, not a symmetry assumption on the anisotropic Q550 potential. No new nonlinear physical IVPs.
