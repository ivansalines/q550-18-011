# Environment and runtime

- Server base: `/root/elab1/hysteresis`
- Runtime: `python3.13` with `numpy`, `scipy`, `matplotlib` and Python standard library.
- Recommended: `OPENBLAS_NUM_THREADS=1` for reproducibility.
- Input: embedded authenticated v18.54a server sendback, verified by SHA-256 and its manifests; the historical model and v18.53z tangent source are imported **from the ancestor**, not reimplemented from memory.
- No external downloads or new nonlinear trajectory IVPs. The full audit includes finite-horizon local 11×11 matrix exponentials from archived trajectories.
- All explanatory documents and code comments are in English. The ZIP name and root directory deliberately match.
- `--preflight`: integrity and math tests; `--smoke`: a few true archived Q550 points; `--require-parent`: full scan and packaged sendback.
