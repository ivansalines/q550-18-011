# Mathematical protocol — v18.54i

Let `q=Q(z) in R5`, `J=DQ`, `z in R11`, original clock `Theta=z[10]`, `E=dTheta`, `s=dTheta/dxi=omega/x`, `u=dq/dxi`, and `A=D_z(dz/dxi)` for frozen external forcing phase. We use `B=D_z(dq/dxi)=s D_z(V)+V tensor D_z(s)` from v18.54h-r1.

For `tau=Theta+f(q)`, define `a=grad f(q)` and symmetric `H=Hess f(q)`:

`C=d_z tau=E+a J`, `L_f=L_0-E.T(a J L_0)`, `J L_f=I5`, `C L_f=0`, `C N=0`, for `N=ker J intersect ker E`.

`D_z dot(tau) = E A + a B + u^T H J`, `S_f=(D_z dot tau)L_f`, and `g_f=(D_z dot tau)N=a B N`. Thus Hessian has no direct effect on the allowed vertical control, while it can change the local source.

If `||a||<=epsilon`, `||H||op<=epsilon`, `||K||F<=M`, and `EA E.T=0`, then

`||S_f + g_f K||F >= max(0, ||E A L_0|| - epsilon[||B L_0||op + ||u|| + M||B N||op])`.

These identities hold at any state with the stated regularity and model assumptions. The 108-node audit evaluates their constants on authenticated Q550 physical traces, but does not provide interval arithmetic enclosures between nodes.

The chirped family `f_eps=eps^2*sin((q_i-a_i)/eps)` has `||grad f_eps||<=eps` while `||Hess f_eps||` need not tend to zero. Separately, at a single authenticated node with `u !=0` and original source vector `S0`, construct symmetric `H_*` with `H_* u=-S0`. The localized `f_delta(q)=0.5 (q-q*)^T H_* (q-q*) exp(-||q-q*||²/delta²)` has `grad f_delta(q*)=0`, `Hess f_delta(q*)=H_*` and `S_f(q*)=0` even though `g_f(q*)=0`. Globally `sup ||grad f_delta|| <= 2||H_*||op delta`, but `||Hess f_delta(q*)||` does not vanish as `delta->0`. This is a constructed local counterexample outside the C²-uniform class; it does not imply global material selection.

Coordinates, norms, and phase convention are explicit; clock monotonicity is checked only along archived traces. The covariance calculation transports the state transformation including its time derivative and Hessian. No full-state recurrence or unique connection is asserted.
