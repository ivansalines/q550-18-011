# Q550 — v18.54g: Passive-Clock Rephasing Rigidity & Dynamical Clock-Definition Audit

This is an **executable scientific bundle**, not a results-only artifact. Its immutable source is the authenticated Q550 v18.54f Fix1 server sendback; that archive includes the complete nested executable genealogy through v18.53t.

**Question.** Is the v18.54f pointwise clock obstruction invariant when one merely relabels the same passive clock? What changes if one *redefines* time by mixing the clock with physical configuration?

**Protocol.** On the full 108-node physical window (`13.05 <= xi <= 25.6`) and all 168 archived finite-h Jacobi matrices, compare:

- Strict passive clocks: `tau=a theta+c`, with `a=0.5, 1, 2`, `a>0`. The constant offset is derivative-invisible.
- State-mixed counterfactual clocks: `tau=theta+beta.q`, with beta in the `q1` or `q5` direction and magnitudes `0.001, 0.01, 0.1`, both signs. These are **not passive clock automorphisms**.
- Coordinate relabeling of the **original** physical clock covector, including the `dR/dxi` correction, versus declaring `tau` to be a new physical clock.
- Five finite-h choices on each of the 168 archived Jacobi maps, all restricted to `xi+h <= 25.6`.

The experiment is *not* designed to find a unique material clock. Exact invariance under a passive coordinate change is a tensor identity; opening a new velocity controller under state mixing is a change of clock definition.

## Server

```bash
cd /root/elab1/hysteresis
B=q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
  bash "$B/scripts/run_on_server.sh" --require-parent \
  2>&1 | tee v18_54g_server.log
```

The launcher works from an arbitrary working directory. It verifies the SHA-256 source manifest, runs algebraic adversarial tests, runs an isolated full-shape mock packaging test, recomputes Q550 results from the authenticated parent and creates:

`q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle_server_sendback.zip`

A local authenticated lightweight preflight may be run with:

```bash
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --smoke
```

## Outputs (only on full server run)

- `results/physical_window_clock_rephasing_nodes.csv` (1620 = 108*15)
- `results/physical_window_clock_rephasing_case_summary.csv` (90 = 6*15)
- `results/physical_window_rephasing_baseline_replay.csv` (108)
- `results/physical_window_rephasing_finite_jacobi.csv` (840 = 168*5)
- `results/physical_window_rephasing_matrices.npz` (authenticated physical-grid source rows and DVN singular values)
- `results/report.json` and `results/SCIENTIFIC_REPORT_SERVER.md`
- Three figures and `OUTPUT_MANIFEST.json` (SHA-256)

**Status at distribution:** synthetic tests and authenticated smoke preflight have passed. The complete six-case Q550 scan belongs to the server; do not mistake an analytic identity for a new dynamical observation.
