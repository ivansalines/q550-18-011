# Scientific decision rules — v18.54a

**Prerequisites:** Parent z ZIP CRC, SHA-256, source (19) and output (9) manifests; 6 authenticated physical traces of length 8961 with 11 state components; reconstructed source error under historical threshold; finite tangent map nonsingular.

**Expected algebraic outcome, not a surprise measurement:** fixed Cartesian velocity lift implies `P skew(DV L) P=0`, hence analytic `B0=0` within floating-point tolerance. Report the magnitude explicitly.

**Numerical zero-lag support:** dyadically shrinking `h` should make `||B_h-B0||` decrease; ratios near 2 suggest first-order leading correction. Compare the unconstrained fitted intercept with analytic B0 at all nodes. If fit fails or ratios are unstable, classify as unresolved finite-horizon extrapolation rather than altering tolerances.

**Alternative lift:** nonzero generalized-velocity B0 is a lift-conditioned infinitesimal result, not an intrinsic physical spin. Report its norm and differences with the Cartesian lift.

**Gauge:** SO(5) conjugation and inverse must restore tensor matrices to floating precision; gauge tests are algebraic checks, not a material holonomy certificate.

**Nonclaims:** No independent nonlinear 11D IVP, no unique lift, no unique material frame or material recurrence. Source phase remains reconstructed from archived 10D measurements. No infinite-time or continuous-time error bound is claimed.

**Failure policy:** Do not package sendback if missing matrices, failed manifest, missing output, or failed variational identity. Do not silently relax science thresholds. Never delete or modify the ancestor ZIP.

**Finite-h support gate used in the report:** all 12 lift histories must have extrapolated intercept error under `0.001` in Frobenius norm, and last dyadic ratios `1.5–2.5`. Otherwise output is classified as an unresolved finite-h extrapolation. These are operational tolerances, not rigorous continuous-time bounds.
