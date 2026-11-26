# Fix1 change log

- No changes to the authenticated original v18.54g source or recorded CSV/NPZ/JSON.
- Recover from preexisting results after a plotting call/signature `TypeError`.
- Invoke original plotter by inspecting its function signature, not an assumed call argument list.
- Rebuild `SCIENTIFIC_REPORT_SERVER.md` from original `report.json`.
- Re-run the original `package_sendback.py` and manifest checks only after row/matrix/clock invariants are met.
- Verify SHA256 of the five original numerical outputs plus report before and after.
- End-to-end synthetic recovery is tested, including deliberate incomplete-data rejection.
