# Q550 v18.54d — Recovery Fix1 changes

- The original `run_audit.py` writes `trace_model_tangent_residual` in `flow_model_trace_consistency.csv`, but erroneously requests `trace_model_dynamics_residual` when building `report.json`.
- This recovery maps that persisted field to the intended diagnostic, without editing the scientific runner or any CSV / NPZ data.
- Authenticates existing 15-source manifest and original c ancestry; checks 2196 local rows, 1872 finite rows, 36 summaries, 366 trace checks, 48 covariance checks, and the six sets of matrices.
- Regenerates only report, Markdown scientific report, seven plots, output manifest and sendback ZIP.
- Leaves the exact unpersisted `parent_54c_replay_max_spin_error` undefined (`null`) and records that its threshold check passed during original execution. No undocumented value is guessed.
- Synthetic end-to-end regression tests also reject missing/misnamed columns and verify packaging CRC.
- No nonlinear or Jacobi integration is repeated.
