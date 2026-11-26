# Mathematical protocol — Q550 v18.54d

All mathematical references and comments are in English for executable reproducibility.

## 1. Kinematics and conditional horizontal lifts

Let `z(xi)` be the model's 11-component state and `q(z)` the mass-normalized physical 5D configuration. Set `J=D_z q` and let `L(z,xi)` be an 11×5 matrix satisfying `J L=I_5`. The six lifts inherited from v18.54c have `E L=0` initially, with `E=dz_10` the passive material-clock coordinate covector.

A locally horizontal variation has `delta_z=L delta_q`. Along the model linearization `delta_z'=A delta_z` with `A=D_z f(z,xi)` (external forcing phase conditioned on the archived history, no independent variation of that forcing).

## 2. Local obstruction

Differentiating the carried horizontal variation and comparing the selected lift at the same instant gives

`C=(I_11-LJ)(A L - dL/dxi)`.

**The derivative sign is minus**, as checked by a synthetic exact Jacobi example. `dL/dxi` includes the dependence on the physical trajectory and reconstructed forcing phase. Two versions are reported:
- `C_model`: differentiating `L` along the model field `f`;
- `C_trace`: differentiating along the derivative of the archived cubic-spline interpolation.

The difference diagnoses trace/model mismatch and must not be silently discarded. The norm of `C` is not a coordinate-free material torsion invariant.

## 3. Finite Jacobi transport

For each selected starting time `xi`, integrate `Phi'=A(s) Phi`, `Phi(xi)=I_11`, to the four horizons 0.00875, 0.0175, 0.035, 0.07, using DOP853 on the fixed, archived source-interpolated trajectory. There is no re-integration of the nonlinear physical state.

At the endpoint put `T=Phi L0`, `Q=J1 T`, `P1=I-L1 J1`. The finite vertical defect is `Delta=P1 T`. Its relative Frobenius norm and velocity/phase components are reported. If `Q` is nonsingular, a *flow-induced* lift can always be constructed:

`L_flow = T Q^{-1}`.

By construction `J1 L_flow=I` and `P_flow T=0`, but `E L_flow` need not vanish and `L_flow` depends on the starting lift and interval. This is a crucial negative control against declaring material uniqueness.

For a smooth interpolation, `Delta/h → C_trace` as `h→0`, unless the archived trajectory/source mismatch or numerical error dominates. `C_model` is separately checked.

## 4. Cross-checks

1. Parent v18.54c SHA-256, CRC, and every source/output manifest entry, and historical full ancestor replay.
2. Six original cases and inherited v18.54c B0 tensors must agree.
3. Direct right-inverse and vertical projection identities at each sample.
4. Gauge covariance under passive constant orthogonal 11D changes of basis, keeping all tensors transformed.
5. Frozen-midpoint `expm(h A_mid)` comparison only as a numerical stencil diagnostic, never as a replacement for Jacobi integration.
6. Extrapolation outside archived temporal domain is prohibited.
7. Explicit trace/model vector-field mismatch at local probes.
8. Report no unique material horizontal lift without a separate physical selection principle and a conditioning/phase check.

## 5. Limitations

The late-time formal-clock extension and reconstructed forcing phase remain restrictions of the genealogy. This experiment may **falsify flow compatibility of a chosen lift** in the stated representation. Finding a flow-compatible right-inverse alone does not prove it is forced by the dynamics or unique, nor does it certify holonomy.
