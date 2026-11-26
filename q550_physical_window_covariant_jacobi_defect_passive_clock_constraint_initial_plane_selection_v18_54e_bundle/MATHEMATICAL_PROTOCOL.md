# Mathematical protocol — Q550 v18.54e

## 1. Restricted physical support

The v18.54d parent includes late **formal-clock** continuation. The new local source selection is `13.05 <= xi <= 25.6`; all newly solved Jacobi IVPs start and end strictly before xi=25.6. The original 11D trace is interpolated with a cubic spline on the authentic archive; **no new nonlinear physical trajectory is simulated**. External forcing phase is reconstructed from the historical 10D source and frozen under state variations, as in v18.54d.

## 2. State-frame metric with explicit pullback

Let `z` have 11 state entries and let `q(z)` and `V(z)` denote the five mass-normalized physical positions and velocities. Define `J=D_z q`, `D=D_z V`, `E=dz_10`, and the full rank matrix `B=[J;D;E]` (11x11). For declared positive scales `wV`, `wTheta`, set `W=diag(I5,wV I5,wTheta)` and `||X||_(W,B)=||W B X||_F`.

This is coordinate covariant **when B is transformed by pullback**: under `z'=R z` with `R` invertible, use `B'=B R^{-1}`, `J'=J R^{-1}`, `L'=R L`, `Phi'=R Phi R^{-1}`. The numerical audit includes a *nonorthogonal* R, and separately compares metric-scale changes. The metric convention is *not* a theorem of material selection.

## 3. Chosen horizontal planes and exact linear Jacobi propagation

For each initial point `t` choose a lift `L0: R5 -> R11` with `J0 L0=I` and `E L0=0`. Evaluate at t+h the selected lift `L1`, likewise satisfying `J1 L1=I` and `E L1=0`. The six historical lifts are `cartesian`, `generalized`, `sasaki`, `semispray`, `energy_shell`, and `energy_shell_eta_0.5`. Three affine families are scanned using alpha in `[-1,-.5,0,.5,1,1.5,2]`:

- `cartesian` to `generalized`;
- `cartesian` to `semispray`;
- `semispray` to `energy_shell_eta_0.5`.

The affine families preserve `J L=I` and `E L=0` identically at either time, up to floating error.

Integrate the linear variational equation `Phi'=A(z(xi),phase(xi)) Phi` from `t` to `t+h` with DOP853. For `T=Phi L0`, `Q=J1 T`, `Delta=(I-L1 J1)T`, define:

- `jacobi_rate = ||Delta||_(W,B1) / (h ||T||_(W,B1))`;
- `L_flow=T Q^{-1}` (if Q nonsingular), the **exact flow-induced right inverse at the endpoint**;
- `clock_rate = ||E L_flow||_F/h`.

Both objectives are conditioned on the initial plane. Their units and scaling are declared; changing the state frame requires re-evaluation. No scalarized arbitrary-weight minimum is used to claim physical selection. Numerical Pareto fronts are computed among the 27 sampled candidate labels for each `(case,t,h)`.

## 4. Passive-clock correction as negative control

When `J e_clock=0` and `E e_clock=1`, the corrected endpoint lift

`L_corrected = L_flow - e_clock (E L_flow)`

satisfies both `J L_corrected=I` and `E L_corrected=0`. This correction generally changes the transported plane and **does not** make the original Jacobi transport invariant. The full metric distance and both repaired constraints are checked.

Thus exact Jacobi invariance and the passive-clock condition are compatible for a *given initial plane* only if its transported plane is already clock compatible. A zero forced by endpoint correction is not a material connection certificate.

## 5. Numerical genealogy and controls

The parent v18.54d CRC, complete SHA-256 source/output manifests, and all nested ancestors are authenticated. Full-window interpolation checks compare model RHS against source-trajectory derivative. 24 finite v18.54d physical-reference values are replayed to confirm the Jacobi implementation. The parent 11D local `C_trace` matrices are mapped to physical frames, never relabeled as invariant torsion. Nonorthogonal gauge transform and four alternative kinetic metrics are explicitly audited.

## 6. Limitations

The source is interpolated, the external drive phase is conditional, and the alpha families are *finite, sampled test families*. The absence of a joint zero is at most an obstruction **within those families**, never a global nonexistence theorem. Late formal-clock results, a unique material horizontal connection, full 11D state closure, and material holonomy are explicitly **not** claimed.
