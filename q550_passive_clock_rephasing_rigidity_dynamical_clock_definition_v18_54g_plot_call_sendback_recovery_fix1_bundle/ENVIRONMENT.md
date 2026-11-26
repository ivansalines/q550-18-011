# Runtime and scope

- `python3.13` recommended, NumPy, SciPy (from original package), Matplotlib for figures.
- Recovery executes only on saved CSV/NPZ/JSON, no nonlinear IVPs or Jacobi IVPs.
- Original v18.54g source SHA256 must match all 15 manifest entries.
- Packager is the authenticated original v18.54g `scripts/package_sendback.py`.
- The six cases and finite window `xi <= 25.6` are explicitly checked.
- `OPENBLAS_NUM_THREADS=1` recommended for deterministic model-side environment.
