# Scientific decision rules — v18.54q

- Reproduce rank(q,V)=10 at the sampled physical states, without presuming a global 5-DOF mechanical Lagrangian.
- Compare the frozen-phase vertical derivative of projected acceleration with the clock-coupled derivative after shifting external forcing phase by the reconstructed phase at the displaced clock.
- Check whether the discrepancy follows the predicted chain rule `phase_rate * dA/dphase * delta_clock`. Report if the chain rule is not numerically stable.
- Along physical traces check `dA/dxi = (dA/dxi)_frozen + (dA/dphase) phase_rate` with finite differences. This is diagnostic for explicit drive variation, not an inverse-variational test.
- Never interpret a difference between fixed-phase and clock-coupled conventions as proof of physical memory, causal delay, lost projectability, or the existence of a unique time-free 10D system.
- No new fit, IVP, kinetic mass tensor, or Helmholtz multiplier is permitted.
