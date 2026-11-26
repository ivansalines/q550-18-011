# Q550 — v18.54i: Uniformly Regular Clock Rephasing & Bounded-Vertical-Selection Obstruction Audit

**Purpose:** Continue the authenticated Q550 v18.54h-r1 analysis without new nonlinear or Jacobi IVPs. Test whether a C²-uniformly small state-dependent clock rephasing can eliminate the original passive-clock source while vertical corrections stay uniformly bounded, and distinguish this from C¹-small but non-C²-uniform curvature counterexamples.

## Server use (Python 3.13, scipy, numpy, matplotlib)

```bash
cd /root/elab1/hysteresis
B=q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54i_server.log
```

`--preflight` performs all synthetic tests, authenticates the full ancestor chain and runs one genuine physical-node smoke test without writing results. `--require-parent` additionally regenerates all CSVs and figures, report JSON/Markdown, output manifest, and the full sendback ZIP adjacent to the extracted root folder.

## Source genealogy

The byte-exact **v18.54h-r1 server sendback** is included under `inputs/`, SHA-256 authenticated, and itself includes the authenticated v18.54h and earlier ancestors. Original numerical files and historical curves remain unchanged; scripts are original or explicitly versioned new scripts. No scripts are reconstructed from figure-only data. The analysis uses the same six physical Q550 trajectories and 108 physical-window nodes, and rejects formal continuations beyond xi=25.6.

## Scientific rules

1. Uniform regularity refers to a global C² derivative envelope on the explicitly declared functions `f(q)`: `||grad f|| <= epsilon` and `||Hess f||_op <= epsilon` for all q. This does not certify other possible nonlinear clock families.
2. The local Xi gradient includes the Hessian term: `E A + grad(f) DQ + uᵀ Hess(f) J`; the vertical control is `grad(f) DQ N`, since `J N=0`, `E N=0`. External forcing phase is frozen in state variations.
3. `||S + g K||_F >= max(0, ||E A L0|| - epsilon[||DQ L0||_op + ||u|| + M||DQ N||_op])` for `||K||_F<=M`, under the authenticated model convention (clock-column Jacobian zero). Distinguish this deterministic inequality from a numerical sample-window certificate.
4. The nonuniform chirp and local Gaussian curvature bump are **counterfactual diagnostics**. The latter is engineered from one physical anchor to cancel the source there despite a zero gradient; its Hessian does **not** converge uniformly to zero and it cannot be promoted to a global/material-time law.
5. The correction uses a declared Euclidean Frobenius norm, no unique material clock or physical holonomy is inferred.

## Deliverables

- CSVs of 7 C²-regular families at 7 epsilon values, with bounded residuals for 4 caps.
- Two high-frequency C¹-small / non-C²-small counterfactuals.
- Gaussian-bump curvature counterexample anchored at a genuine physical node.
- Independent finite difference and covariance checks, report.json, scientific Markdown, 3 plots, SHA-256 manifest and server ZIP.
- Full source genealogy with script provenance.
