# Q550 v18.54i — NumPy Scalar Fix1

Original ancestor remains byte-exact and is checked against its SOURCE_MANIFEST.

Two pure scalar conversions in scripts/geometry_i.py were changed:

- `float(a@u)` -> `(a@u).item()` inside `clock_rate`.
- `float(rhs[10] + a@(...))` -> `float(rhs[10] + (a@(...)).item())` in the independent finite-difference clock-rate evaluation.

No Jacobian, equation, parameter, sample, or curve was changed. New regression test exercises both branches. Only scripts/geometry_i.py and scripts/run_on_server.sh differ from the original; the latter adds one test line. New artifacts are FIX1_CHANGELOG.md and tests/test_numpy_scalar_regression.py.
