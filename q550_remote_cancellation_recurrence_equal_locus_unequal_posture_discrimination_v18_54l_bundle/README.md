# Q550 v18.54l — Remote Cancellation Recurrence & Equal-Locus Unequal-Posture Discrimination Audit

**Scope:** frozen nine-center clock curvature from authenticated v18.54j fix1, inherited v18.54k remote candidate; no refit, no new IVP. Evaluate source decomposition and out-of-window posture with physical interpolations authenticated through v18.54i fix1 -> v18.54h r1 lineage.

## Run from /root/elab1/hysteresis

```bash
B=q550_remote_cancellation_recurrence_equal_locus_unequal_posture_discrimination_v18_54l_bundle
unzip -q "$B.zip"
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight 2>&1 | tee v18_54l_preflight.log
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent 2>&1 | tee v18_54l_server.log
```

Outputs in `results/`: report.json, diagnostic_pairs.csv, refined_remote_profile.csv, cross_case_remote.csv, figures and scientific report. The sendback ZIP is written in the parent `hysteresis` folder.

**Interpretation warning:** swapping geometric and kinematic components is a mathematical counterfactual, *not* a physically integrated trajectory. Nearness in 5D q does not establish equality of full 11D state or common physical phase. Sources are from CubicSpline-reconstructed physical ancestry; refined grids do not reduce ancestor integration error. See SCIENTIFIC_DECISION_RULES.md.
