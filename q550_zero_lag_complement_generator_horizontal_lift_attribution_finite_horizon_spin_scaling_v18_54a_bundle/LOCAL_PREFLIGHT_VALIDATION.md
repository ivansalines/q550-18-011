# Q550 v18.54a — local preflight validation

**Scope:** no new nonlinear Q550 integrations; only source verification, synthetic tests, and one small real-data smoke replay.

- Source manifest: verified.
- Authentic v18.53z parent: verified, 19/19 source hashes, 9/9 output hashes; ZIP CRC passes.
- Synthetic lift/zero-lag/gauge tests: PASS.
- Regression test of ZIP packaging, manifest and folder structure: PASS.
- Authentic smoke: original seed + shared kappa, two lifts, three horizon values, five sample times: PASS.
- Analytic variational-identity maximum relative discrepancy in smoke: 5.47e-10.
- Cartesian fixed-velocity analytic B0 mean Frobenius: 2.69e-16.
- Generalized fixed-velocity analytic B0 mean Frobenius: ~0.3757075.
- Cartesian mean finite-h spin norm at h=0.07,0.035,0.0175: 0.1170111,0.0587714,0.0294513.
- Generalized mean finite-h spin norm at those horizons: 0.3916848,0.3805216,0.3770147.
- Main 6-trace × 2-lift × 6-horizon run: **not executed locally**; reserved for the server.

**Important:** the small pilot confirms the expected lift dependence and first-order scaling in a sampled case. It does not certify a unique material connection, an independent forcing replay, or material recurrence.
