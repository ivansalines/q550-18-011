# Q550 v18.54n — Constitutive Kinetic Connection & Remote Cancellation Transport Audit

## Scientific scope
Construct and check the Levi-Civita connection of the physical 5D kinetic **embedding candidate** inherited from v18.54m. In Cartesian physical q coordinates this is flat. A polar chart of the two planar pairs has nonzero Christoffel symbols; chart-covariant cancellation geometry must agree with the Cartesian result. Freeze the nine-centre clock coefficients from v18.54j; use authenticated physical traces from v18.54i, inherited through v18.54m. No refits or new IVPs. No claim of material resonance.

This does **not** derive a unique constitutive connection on full 11D: the pullback rank is five and is degenerate. Any 11D connection or nontrivial curvature needs additional model-based kinetic information and independent verification.

## Server use
```bash
cd /root/elab1/hysteresis
B=q550_constitutive_kinetic_connection_remote_cancellation_transport_v18_54n_bundle
unzip -q "$B.zip"
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54n_server.log
```

Outputs: `results/chart_covariant_remote_profile.csv`, `results/model_connection_markers.csv`, `results/report.json`, `results/SCIENTIFIC_REPORT_SERVER.md`, and complete-name `*_server_sendback.zip` beside the bundle directory.

Python source and documentation in English. Python cache is excluded from manifest and disabled in run script.
