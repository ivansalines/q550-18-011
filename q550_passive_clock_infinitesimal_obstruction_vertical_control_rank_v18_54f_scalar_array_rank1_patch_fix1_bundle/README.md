# Q550 v18.54f — NumPy rank-one scalar Fix1

This is a **non-destructive overlay**, NOT a replacement for the original Q550 v18.54f archive.

## Failure corrected

The exact original expression `float(g@g.T)` attempted to convert a 1×1 NumPy array to a Python float. Modern NumPy rejects this operation. The fix is strictly `float((g@g.T).item())`. The algebraic formula, rank decision, original physical inputs, model, and Q550 result code remain identical.

## Files and provenance

- `scripts/apply_fix1.py`: verifies original 15-file source manifest and the **exact expected SHA-256** of `scripts/control_geometry.py`, then atomically builds a new fixed sibling directory.
- New directory: `q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_fix1_bundle/`.
- The new directory includes the authentic original v18.54e parent sendback and every listed source input, with an updated source manifest, plus `FIX1_PROVENANCE.json` (also SHA-256 listed).
- Original v18.54f folder and ZIP are **never changed**. No previous physical audit result is inherited.
- `run_fix1.sh`: first verifies patch integrity and original manifest, performs the patch, verifies fixed manifest, then invokes the **original complete server workflow** on the fixed copy.

## Server run

```bash
cd /root/elab1/hysteresis
P=q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_scalar_array_rank1_patch_fix1_bundle
unzip -q "$P.zip"
set -o pipefail
PYTHON_BIN=python3.13 OPENBLAS_NUM_THREADS=1 \
bash "$P/run_fix1.sh" --require-parent 2>&1 | tee v18_54f_fix1_server.log
```

Optional smoke: `bash "$P/run_fix1.sh" --smoke`.

## Expected output

`q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_fix1_bundle_server_sendback.zip`

The sendback has `FIX1_PROVENANCE.json` and corresponding authenticated SHA-256 entries. It must pass `SOURCE_MANIFEST_PASS 16 files` and the full 108-node audit.
