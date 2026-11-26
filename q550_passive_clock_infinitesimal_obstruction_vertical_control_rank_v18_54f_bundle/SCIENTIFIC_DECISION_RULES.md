# Scientific decision rules

- If `rank(E A N)=0` at a node within declared numerical tolerance while `||E A L||` is significantly nonzero, classify it as a **pointwise rank-zero passive-clock obstruction** on the entire affine constrained lift family.
- If clock control rank is one, quantify the minimal-norm corrective `K` and its conditioning; do not assert obstruction if a suitable correction is available.
- If source and controller are both near zero, the clock condition is locally underdetermined; no obstruction is certified.
- Check covariance, full constrained rank, norm identity `EAN` versus `EA P_V`, and all six historical lifts. Any failure invalidates a strong claim.
- For the finite-horizon comparison, record numerical first-order consistency and convergence ratio; do not reinterpret the physical-window sample as a continuous theorem.
- Distinguish pure algebraic identities from new model-dependent sampled numerical observations; no unique material connection/holonomy certificate.
