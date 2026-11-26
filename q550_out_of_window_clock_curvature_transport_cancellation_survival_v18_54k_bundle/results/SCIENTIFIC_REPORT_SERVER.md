# Q550 v18.54k — Frozen Clock-Curvature Out-of-Window Survival

**Classification:** frozen-clock numerical diagnostic only; no material-clock certificate.

Parent-j nine-center w=.12 weights are replayed exactly and held fixed throughout all cases.

Total samples: 4452; cases: 6; xi range: 13.05–25.6.

| Case | Clock | Outside-fit RMS ratio | Fraction improved | Minimum sampled clock rate |
|---|---|---:|---:|---:|
| autonomous__autonomous | single_w0p2 | 1.04982 | 0.0075 | 1.6788 |
| autonomous__autonomous | stitched_9_w0p12 | 1.49834 | 0.0564 | 1.67828 |
| autonomous__original | single_w0p2 | 1.04982 | 0.0075 | 1.6788 |
| autonomous__original | stitched_9_w0p12 | 1.49833 | 0.0564 | 1.67828 |
| autonomous__shared | single_w0p2 | 1.04982 | 0.0075 | 1.6788 |
| autonomous__shared | stitched_9_w0p12 | 1.49834 | 0.0564 | 1.67828 |
| original__autonomous | single_w0p2 | 1.04982 | 0.0075 | 1.67881 |
| original__autonomous | stitched_9_w0p12 | 1.49834 | 0.0564 | 1.67828 |
| original__original | single_w0p2 | 1.04982 | 0.0075 | 1.67881 |
| original__original | stitched_9_w0p12 | 1.49834 | 0.0564 | 1.67828 |
| original__shared | single_w0p2 | 1.04982 | 0.0075 | 1.67881 |
| original__shared | stitched_9_w0p12 | 1.49834 | 0.0564 | 1.67828 |

## Limitations

- Physical trajectories and variational objects are reconstructed from authenticated ancestry through CubicSpline interpolations, not new IVPs.
- Out-of-window is a prediction within inherited xi support, not an extrapolation to unobserved dynamical time.
- Curve shape and component endpoints are finite-grid observations, not continuous interval certificates.
- The frozen stitched fit was optimized on one case only. Cross-case transfer is not a shared physical clock proof.
- Ratio below 1 is improvement, not complete cancellation. A source ratio below 0.1 is at least 90 percent relative norm reduction.
- Positive clock rate at sampled xi points is not a global monotonicity theorem.
- No material constitutive clock, unique selection, or global nonexistence is certified.
