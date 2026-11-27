# Q550 v18.54m — Model-Kinetic Metric Remote Posture & Covariant Cancellation Audit

Authentic genealogy: embedded v18.54i fix1 authenticated parent and exact v18.54l-reused frozen-clock reconstructors. All Python scripts, observations, and referenced inputs included.

Run from the usual workspace:

```bash
B=q550_model_kinetic_metric_remote_posture_covariant_cancellation_v18_54m_bundle
unzip -q "$B.zip"
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --preflight
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 bash "$B/scripts/run_on_server.sh" --require-parent
```

The output ZIP is created next to the bundle directory. Requires Python 3.13, NumPy, SciPy, Matplotlib. All material is English-only. Do not re-fit the clock. All computations operate on authenticated interpolated traces, no new IVPs.

IMPORTANT: The q-coordinate embedding is *not independently proven* to be the full physical kinetic metric. Its pullback is semidefinite on 11D. The audit will not claim a genuine covariant parallel transport unless a model-derived affine connection is established.
