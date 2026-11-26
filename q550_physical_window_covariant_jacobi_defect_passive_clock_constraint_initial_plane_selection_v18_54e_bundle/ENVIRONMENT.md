# Environment and reproducible execution

- Platform: Linux / server `/root/elab1/hysteresis`.
- Python: 3.13, NumPy, SciPy, Matplotlib.
- Set `OPENBLAS_NUM_THREADS=1` for deterministic small dense solves.
- Source input: a copy of the byte-identical `q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle_server_sendback.zip` nested under `inputs/`, pinned by SHA-256.
- No network access, no external state database, no new Q550 nonlinear IVP.
- Server entrypoint: `bash scripts/run_on_server.sh --preflight`, `--smoke` or `--require-parent`.
- File path rule: every launcher enters its own archive root using `dirname BASH_SOURCE`, and all Python paths are resolved relative to source `__file__`. No cwd-dependent script lookup.
- Produces a complete ZIP sendback that contains the parent archive and all executable Python sources.
