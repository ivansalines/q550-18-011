# Decision rules — v18.54r

1. An invertible local (q,V,clock) chart is necessary but does not imply an autonomous mechanical reduction.
2. No reference trace may be used to correct/restart either forward integration, except for the shared initial state; all later authenticated data serve evaluation only.
3. Compare reduced IVP to independently integrated full 11D IVP and both to authenticated interpolation. Vary horizon and maximum step.
4. Record numerical inversion failures and early chart breakdown; never drop failed cases.
5. Both dynamics use the authenticated external phase function. The autonomous **lift** denotes the full 11D state benchmark; it does not imply phase-free autonomy in the nonautonomous forcing.
6. No mass tensor, regular Lagrangian, global projectability, material-memory or autorisonance certificate follows from a successful replay.
7. The path-integrated physical velocity observable is a local construction; before physical interpretation test the integrability/closure of J_V and correspondence to the exact model observable.
