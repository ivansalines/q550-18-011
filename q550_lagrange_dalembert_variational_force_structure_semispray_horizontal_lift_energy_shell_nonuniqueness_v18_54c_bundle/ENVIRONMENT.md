# Q550 v18.54c — Environment and reproducibility

- Recommended server: Linux, Python 3.13, NumPy, SciPy, Matplotlib. Python 3.11+ is otherwise suitable for the audit scripts.
- All reports, comments, source identifiers and CSV columns are in English.
- Parent archive: original v18.54b server sendback, embedded unchanged under `inputs/` and pinned by SHA-256 in `inputs_config.json`.
- Ancestor chain verified by the parent b runtime: v18.54a → v18.53z → v18.53y → x → w → v → u → t and further historic embedding and solver files.
- Runtime: 6 traces × 61 nodes; no new nonlinear integrations. Source arrays are authenticated; secondary post-processing includes force finite differences and lift algebra.
- Use `OPENBLAS_NUM_THREADS=1` for predictable numerical behavior. `--smoke` only processes one case/three nodes.
- Bundle ZIP root matches the full archive stem. Never rename the internal root alone.
- The output package root matches its descriptive filename and carries actual scripts, input, results, source/output manifests and hashes.
