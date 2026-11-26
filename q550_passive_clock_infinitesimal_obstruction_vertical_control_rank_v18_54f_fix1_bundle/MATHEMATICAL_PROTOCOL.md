# Mathematical protocol — Q550 v18.54f

## 1. Admissible lift space

At state `z`, let `J=D_z q` be 5×11, `E=d Theta` be 1×11, and `H=[J;E]`. The admissible right inverses satisfy `J L=I_5` and `E L=0`. If `rank H=6`, the vertical correction space `V=ker H` has dimension exactly five. Choose an orthonormal 11×5 basis `N` for `V`. Every admissible lift is `L=L_0+N K`, with arbitrary real `K` (5×5). This is an identity for linearized lifts at the fixed point; no finite-trajectory material selection is assumed.

## 2. Infinitesimal clock source and vertical control

Let `A=D_z f` be the authentic 11D Jacobian with archived external forcing phase frozen under variations. Since `E` is a constant coordinate selector and `E L=0` along the chosen smooth lift family, the phase row of the *clock-preserving* horizontal defect is

`E (I-LJ)(A L - dL/dxi)=E A L`.

Define `g=E A N` (1×5), and `b=E A L_0` (1×5). Changing to another admissible lift changes the clock row by `g K`. If `g=0` and `b != 0`, no admissible vertical correction can cancel the instantaneous clock response. Because `g` is 1×5, its algebraic rank is zero or one, not five. The dimensions 11 (state), 6 (constraint codimension), 5 (vertical kernel) and 0/1 (clock-control rank) are always reported separately.

For numerical classification use a **declared** absolute/relative threshold on `||g||`. An independent test uses the basis-free orthogonal projector `P_V=I-H^T(H H^T)^{-1}H` and verifies `||E A P_V|| = ||g||`. We also compute the least-squares residual `min_K ||b+gK||` and project `E A` onto the row space of `H`. The intrinsic row coefficients are read from `E A H^+`, not guessed.

## 3. Full family and covariance checks

Evaluate the six historical lifts and also a deterministic arbitrary vertical correction. Verify all satisfy `J L=I`, `E L=0`. Under a constant, invertible, nonorthogonal state change `z'=Rz`, transform `A'=R A R^-1`, `J'=J R^-1`, `E'=E R^-1`, `N'=R N`, `L'=R L`. Then `E'A'N'=EAN` and `E'A'L'=EAL` (algebraic covariance). No Euclidean norm in arbitrary state coordinates is claimed material invariant. The physical clock row is unchanged by this consistent passive transformation.

## 4. Physical window and finite-horizon independent consistency

Exactly the 108 authenticated v18.54e local nodes must lie within `13.05 <= xi <=25.6`. Reuse its 168 authenticated 11×11 Jacobi matrices (`28` per case), without new integrations. For each of six historical initial lifts and a deterministic vertical perturbed lift, recompute the flow-induced endpoint lift `L_flow=Phi L0 (J1 Phi L0)^-1`. Compare `E L_flow/h` to the local source `E A(t0) L0`. This is a consistency *trend*, not an exact identity at finite h; the first-order limit is the analytical clock source.

## 5. Conditioning and limitations

- The 11D source is spline interpolated from a prior nonlinear Q550 trace; external phase is reconstructed, and frozen under linearized state variations.
- The clock constraint `E L=0` is a declared passive-material-clock convention, not a model-invariant geometrical law by itself.
- Even a rank-zero vertical controller at all sampled nodes proves only a **conditional pointwise** obstruction. It does not preclude changing the clock definition, allowing control outside `ker J∩ker E`, or adding missing dynamical degrees of freedom.
- No new nonlinear IVPs, no new Jacobi IVPs, no physical closure or material holonomy are inferred.
