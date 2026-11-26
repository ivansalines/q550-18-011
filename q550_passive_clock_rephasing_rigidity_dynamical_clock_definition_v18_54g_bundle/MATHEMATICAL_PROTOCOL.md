# Mathematical protocol — Q550 v18.54g

Let `z` be the historical 11D Q550 state, `q(z)` its five mass-normalized physical configuration coordinates, `J=D_z q`, `A=D_z f` the source-constrained tangent generator and `D_V=D_z(dq/dxi)` the physical Cartesian velocity Jacobian. The archived clock is the scalar theta, `E=D_z theta`.

The original constrained lift satisfies `J L_0=I_5`, `E L_0=0`. The 5D vertical basis `N` spans `ker[J;E]`. The v18.54f identity at physical nodes is `E A N=0` and `E A L_0 != 0` (conditional on archived sources and tolerances).

## 1. Strict passive automorphisms

`tau = a theta + c`, `a>0`, with constant `c`. The new clock is merely a unit/zero-origin relabeling. The physical covector scales as `aE`; the source scales `a E A L_0`, so the **normalized** source remains unchanged. The vertical map is `a E A N=0`. Clock rescaling does **not** remove the obstruction.

## 2. Affine state-mixed clocks (counterfactual)

`tau = a theta + beta q(z) + c` with constant beta (1x5).

`E_tau = a E + beta J`, and a new admissible lift is

`L_tau = L_0 - e_theta ((E_tau L_0)/a)`.

Since `J e_theta=0`, `E e_theta=1`, this satisfies `J L_tau=I_5`, `E_tau L_tau=0`.

The instantaneous clock-rate derivative is

`S_tau = D_z(d tau/dxi) = a E A + beta D_V`.

Its vertical controller and lifted source are `G_tau=S_tau N`, `b_tau=S_tau L_tau`. At rank one, the least-norm correction is `K=-G_tau.T b_tau/(G_tau G_tau.T)`, so `G_tau K=-b_tau`. This is **a different clock constraint**, not a proof that the original physical clock obstruction was canceled. For a small mixing amplitude, the required correction can diverge as `1/|beta|`.

## 3. Coordinate covariance versus clock redefinition

The local Jacobian of the coordinate relabeling is `R=I_11` except its last row is `aE+beta J`. The time derivative `dot R` has last row `beta (D_V - J A)` because `dJ/dxi=D_V-JA` along the source dynamical trajectory and `qdot=V`.

The tangent generator in relabeled coordinates is

`A_new = R A R^-1 + dot R R^-1`.

If the **original** physical clock covector is carried along, it is `E_old_new=E R^-1`, with `dot E_old_new=-E_old_new dot R R^-1`. Its clock derivative is

`(E_old_new A_new + dot E_old_new) R L_0 = E A L_0`.

The corresponding vertical controller is `E A N`. Thus a mere coordinate change cannot erase the physical obstruction.

If **instead** the new coordinate tau is declared to be the clock, the relevant row is `E A_new R = a E A + beta D_V`, and the new controller can have rank one. Those are different scientific questions.

## 4. Finite-horizon archive replay

For each archived 11D Jacobi propagator Phi between physical nodes, normalize the transported horizontal plane by `Q=J_1 Phi L_tau`, then `Lflow=Phi L_tau Q^-1`. Evaluate `E_tau(xi+h) Lflow /h` and compare to local `S_tau(xi) L_tau` for five selected clock definitions. Check explicit covariance of the endpoint coordinate-relabeling `R_1 Phi R_0^-1`.

All combinations use `xi+h<=25.6`. No nonlinear or tangent IVP is rerun. The archived external drive phase is frozen in the 11D state variations.
