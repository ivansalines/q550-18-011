# Q550 — v18.54f

**Passive-Clock Infinitesimal Obstruction & Vertical-Control Rank Audit**

## Purpose

Test the entire instantaneous admissible vertical correction subspace, not just the 27 sampled planes of v18.54e. On each authenticated physical-window node, compute the rank and norm of the clock-control functional `E A|ker J ∩ ker E` and the unavoidable clock drive `E A L` for any admissible right inverse `J L=I, E L=0`. Reuse, rather than re-integrate, the 168 Jacobi endpoint maps from v18.54e to inspect the finite-horizon trend. All conclusions are conditional on the model, the frozen external phase, and the passive-clock convention.

## Run on server

```bash
cd /root/elab1/hysteresis
B=q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_bundle
unzip -q "$B.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54f_server.log
```

Expected generated archive beside bundle: `q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_bundle_server_sendback.zip`. The parent archive is included in the sendback.

## Validated local preflight

- `bash scripts/run_on_server.sh --smoke` runs small authentic replay; it DOES NOT produce the full report.
- Full mode writes CSV, NPZ, JSON, scientific report, figure, and output manifest, then packs a sendback.
- The preflight validates source SHA-256, synthetic rank/gauge tests, code paths, and ancestor integrity.

## Scientific interpretation

A zero control rank together with a nonzero clock source is an instantaneous obstruction **for the full affine family of lifts** satisfying these two linear constraints, at the tested state. It is not a global theorem on untested trajectories, phase rules, alternative clock conventions, or material holonomy. See `MATHEMATICAL_PROTOCOL.md` and `SCIENTIFIC_DECISION_RULES.md`.
