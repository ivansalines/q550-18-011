# Mathematical protocol — Q550 v18.54a

Let `z(xi)` be the authentic 11-component Q550 trace, and `q(z) in R^5` its mass-normalized physical position. Define physical Cartesian velocity `V(z)` and `r(z)=omega/x(z)` so that

\[
q'=r V,\qquad e=V/\|V\|,\qquad P_e=I-ee^T.
\]

The historical v18.53z horizontal lift `L(z): R^5 -> R^11` satisfies `Dq L = I_5`. We use two declared lifts: fixed generalized velocity and fixed Cartesian velocity. In the latter, `D_z V L=0` by construction.

For the 11D flow derivative `M(h)=D_z Phi_{xi+h,xi}` and map

\[
F_h=D_z q(z(xi+h))\,M(h)\,L(z(xi)),\quad F_0=I_5,
\]

its instantaneous derivative, holding the external forcing history fixed, is

\[
F'_0=D_z(q')\,L=r(D_z V)L+V\otimes(D_z r\,L).
\]

Under complement projection, the clock-rate term vanishes, hence

\[
B_0=P_e\,\operatorname{skew}(r D_zV\,L)\,P_e.
\]

**Exact identity conditional on lift:** for the fixed-Cartesian-velocity lift, `B0=0`. For fixed generalized velocities, `B0` may be nonzero. This identity does not choose the unique material connection.

The finite-horizon diagnostic is inherited unchanged:

\[
\widetilde M_h=\exp(h A(z(xi+h/2))), \quad
\widetilde F_h = Dq(z(xi+h))\,\widetilde M_h\,L(z(xi)),
\]
\[
U_h=\operatorname{polar}_{SO(5)}(\widetilde F_h),\qquad
B_h=P_e\frac{U_h-U_h^T}{2h}P_e.
\]

For each authentic history and each lift, sample 61 time points and horizons
`h = 0.07, 0.035, 0.0175, 0.00875, 0.004375, 0.0021875` in xi units. Archive all 5×5 tensors. Report `mean ||B_h||_F`, `mean ||B_h-B0||_F`, the dyadic ratio, and the finite-h fit

\[
B_h = B_0^{fit} + h B_1^{fit} + h^2 B_2^{fit}.
\]

The fit is an **unconstrained diagnostic**, not an independent proof of convergence. Report the discrepancy `||B0^fit-B0^analytic||` and the RHS-versus-spline mismatch from the inherited model. Compare the analytic generator with the independent directional derivative identity `(Dq)'L + Dq A L`.

An SO(5) rotation conjugates `B` homogeneously. Pull back to a fixed frame to confirm algebraic covariance. This does not certify a material holonomy.

All near-return windows and some source samples extend beyond xi=25.6; these are formal clock continuations, not independently observed recurrences.
