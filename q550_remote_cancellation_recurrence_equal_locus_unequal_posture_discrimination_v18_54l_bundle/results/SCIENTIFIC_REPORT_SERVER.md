# Q550 v18.54l — Remote Cancellation Recurrence & Equal-Locus Unequal-Posture Discrimination

**Classification:** numerical diagnostic only; no new IVP, no refit, no proof of physical recurrence.

Anchor xi = 14.471000; remote minimum xi = 21.991000000; ratio = 0.0109068957; baseline = 3.38294666.
5D q distance = 0.228650917; 11D state distance = 14.1109223; velocity cosine = 0.990261717320435.

| Grid | Min xi | Min ratio | Baseline norm |
|---:|---:|---:|---:|
| 101 | 22.060000000 | 0.01343 | 3.38674 |
| 301 | 21.991000000 | 0.0109069 | 3.38295 |
| 601 | 21.991000000 | 0.0109069 | 3.38295 |

## Counterfactual posture swaps

All swaps are *algebraic* controls, not physical trajectories.

- actual_remote_ratio: 0.0109068957
- anchor_u_at_remote_geometry_ratio: 0.0180117479
- anchor_DQL_at_remote_geometry_ratio: 0.0112223629
- anchor_u_and_DQL_at_remote_geometry_ratio: 0.018129272
- anchor_baseline_with_remote_correction_ratio: 0.0315726736

## Scope limitations

- 5D q-nearness alone does not imply 11D state/velocity equality.
- The 11D coordinates are representation-dependent and their Euclidean norm is not a model-natural metric.
- Only interpolation of inherited authenticated traces; grid refinement is not integration-error refinement.
- Pointwise source cancellation does not prove resonant transport or a globally selected material clock.
