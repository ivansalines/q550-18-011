# Scientific decision rules (v18.54l)

- Report independently: 5D locus distance, full 11D state separation, q-velocity cosine/speed, tangent source cosine and norm, frozen correction alignment, and clock rate.
- Primary remote candidate must be a contiguous dense-grid region with ratio <=0.1 and non-small baseline; record resolution sensitivity of minima at 101/301/601 points over [21.7,22.6].
- Distinguish cancellation source terms `a DQ L` (gradient/Jacobian) and `u H` (Hessian transport). Check the exact vector sum against direct evaluation.
- Equal-locus/unequal-posture means small q-separation and non-negligible velocity / state / tangent separation under explicit tolerances; no ungrounded universal binary claim.
- Counterfactual swaps may change the correction term; they are nonphysical algebraic tests, not causal proofs. Never call them a realizable solution.
- A small corrected/base ratio can be driven by a near-zero denominator or trivial baseline; report absolute norms and a denominator floor.
- A recurrence-like sampled low ratio does not certify periodicity, invariant geometry, stability, material selection, or unique clock.
