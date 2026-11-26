# Q550 v18.54g — Plot Call & Sendback Recovery Fix1

## Scope

The original physical-window rephasing computation completed all 6 cases, all 108 physical nodes, 1,620 local comparisons and 840 archived finite-Jacobi comparisons, then stopped after saving `results/report.json` because a cached ancestor `plot_summary` function (the v18.54f version takes 3 arguments) shadowed the local v18.54g plotter (which takes 4 arguments). The recovery imports the authenticated v18.54g plotter **by absolute file path**, rather than trusting the module search path or module cache.

This fix's intended behavior is **existing outputs only**: it validates the original 15-file manifest and all six persisted numerical/report outputs, re-creates three PNG figures, writes the scientific report from the already stored JSON, checks that input numerics remain byte-for-byte identical, and calls the original `package_sendback.py` to certify the sendback. No ODEs or Jacobi integrations are rerun. The original source manifest is unchanged.

## Server command

```bash
cd /root/elab1/hysteresis
P=q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_plot_call_sendback_recovery_fix1_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
bash "$P/run_recovery.sh" 2>&1 | tee v18_54g_plot_fix1_recovery.log
```

Original directory expected as a sibling:
`q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle`.

If another safe location is needed, set `Q550_V1854G_ROOT=/actual/path`.

The patch includes exact small copies of the original v18.54g plotter and packager **for synthetic regression testing only**; the live recovery uses the corresponding authenticated files from the original server directory. The original ZIP and SHA256 source manifest are preserved. The new sendback is created adjacent to the original folder as:
`q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle_server_sendback.zip`.

Optional isolated preflight (without authentic files): `bash "$P/run_recovery.sh" --preflight`.

## Important limitation

This recovery depends on the numerical CSV/NPZ/report having been persisted before the crash. It exits on missing/corrupt/incomplete files; it will not synthesize physical measurements or reconstruct them from guessed values.
