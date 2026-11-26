# Environment

- Python 3.13
- numpy, scipy, matplotlib
- `OPENBLAS_NUM_THREADS=1` recommended for reproducibility
- No internet, no external API, no new physical or Jacobi IVPs
- Script entrypoints resolve directory paths from `__file__`, not the current shell directory
- Any `*.pyc`/`__pycache__` are discarded from source ZIP and not included in manifests
