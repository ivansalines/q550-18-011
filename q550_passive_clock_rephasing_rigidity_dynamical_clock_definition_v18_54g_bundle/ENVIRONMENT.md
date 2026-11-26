# Environment and reproducibility

Python 3.13 on server; NumPy, SciPy, Matplotlib. `OPENBLAS_NUM_THREADS=1` recommended for deterministic small-matrix decompositions. Source and output checksum manifests are SHA-256. The 11D clock scalar and physical Cartesian 5D configuration are exactly the same as in the authenticated v18.54f Fix1 ancestor. `Q550-v18.54g` introduces no new fitted physical parameter.

Run only `scripts/run_on_server.sh` from any working directory; no manual path rewriting is required. The script checks its own SHA manifest before running. Parent archives and results are verified before use. Full nonlinear and Jacobi integrations remain on the user server's historical provenance and are not repeated by this audit.
