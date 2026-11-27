# Q550 v18.54r — Autonomous Lift vs Phase-Driven Reduced Dynamics & Trajectory Reconstruction Audit

Purpose: compare two independently integrated forward IVPs: a 10D (q,V) local reduced reconstruction with prescribed forcing phase and a complete 11D RHS benchmark. Later authenticated trajectory samples are used only for post-integration comparisons. No phase-free autonomous 10D law is postulated.

The reduced RHS still calls the authenticated 11D vector field through a fixed-clock local inverse. This is a **conditional projectability reconstruction**, NOT an independently identified physical 10D law. A positive comparison means the local chart and numerical reduction reproduce dynamics over the specified window, not that physical memory, variationality, or independent autonomy has been demonstrated.

Run `bash scripts/run_on_server.sh --preflight` and `bash scripts/run_on_server.sh --require-parent` with `PYTHON_BIN=python3.13`, `OPENBLAS_NUM_THREADS=1`. The full run uses numerical IVPs on the user's server.

The original v18.54q ancestry is included: authenticated v18.54i fix1 ZIP, reconstructed original RHS and geometry source, phase drivers and manifests. CSV and JSON output, source and output SHA-256 manifests, packaging script included.
