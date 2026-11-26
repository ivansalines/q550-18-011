# Decision rules — Q550 v18.54d

- Do not classify `--smoke` as a full physics audit.
- Validate 6 authenticated cases, 2,196 local lift evaluations (6×61×6), 1,872 finite comparisons (6×13×4×6) and 312 **linear** Jacobi IVPs.
- Validate right inverses (`JL=I`) and finite vertical projection (`J1 Delta=0`) to declared tolerances, plus gauge test and ancestry checks.
- Report **both** `C_model` and `C_trace` and their difference. A failure of their agreement is a trace-reconstruction limitation, not evidence of material torsion.
- The baseline zero-lag complementary spin `B0` from v18.54c and the Jacobi vertical compatibility defect `C` are **different mathematical quantities**. One can be zero without the other being zero.
- A conditioned lift is compatible with the sampled flow only if the finite/h-local defect falls below a declared tolerance in the chosen state geometry; do not silently interpret small values as exact zero.
- Inspect the 5×5 conditioning `cond(J1 Phi L0)`; do not apply the flow-induced right inverse when it is singular.
- The flow-induced lift's compatibility is a tautology once the start lift is supplied, not a material selection criterion. The passive-clock defect can be nonzero.
- Do not mistake a gauge-covariance identity for a measurement of physical SO(11) symmetry.
- No unique physical/material connection, exact nonlinear state recurrence, full 11D closure or physical holonomy certificate follows automatically.
