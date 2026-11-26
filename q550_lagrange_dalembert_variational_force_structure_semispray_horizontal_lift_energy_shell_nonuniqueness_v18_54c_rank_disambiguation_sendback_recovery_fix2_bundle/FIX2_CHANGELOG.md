# Fix2 changelog

- Corrected Fix1's mistaken gate `phase_space_sasaki_rank == 5` to `== 11` for the 11×11 state metric.
- Added case-summary rank check `min_sasaki_rank == 11`.
- Recomputed `rank(V.T @ Omega) == 5` and vertical isotropy using the unchanged original `variational_geometry.py`.
- Kept the report field `canonical_symplectic_vertical_orthogonal_rank` at its original scientific meaning (5), and added `phase_space_sasaki_metric_rank` (11).
- Added a regression test that deliberately rejects a falsified `phase_space_sasaki_rank = 5`.
- Left original Q550 scripts, output CSV/NPZ, and historical parent unchanged.
