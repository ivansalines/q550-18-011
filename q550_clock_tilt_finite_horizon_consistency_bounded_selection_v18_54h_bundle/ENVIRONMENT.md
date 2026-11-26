# Environment

Preferred: Python 3.13, NumPy, SciPy and Matplotlib (headless backend). `OPENBLAS_NUM_THREADS=1`. SHA-256, zipfile, csv, json are from the standard library. No Internet connection or external server files are required after extracting the bundle. The only long computations are the new linear Jacobi IVPs, performed on the user's server; no new 10D/11D physical nonlinear IVPs.

All inputs are authenticated from the pinned historical v18.54g server sendback. The model's forcing phase is reconstructed from the authenticated historical trace and frozen in the 11D state Jacobian. Figure module imports have a unique fully qualified path to avoid the v18.54f/v18.54g `plot_summary` module collision.
