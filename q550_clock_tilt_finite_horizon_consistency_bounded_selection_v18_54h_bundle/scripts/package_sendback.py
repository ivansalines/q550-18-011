#!/usr/bin/env python3
"""Strict output cardinality and manifest checks plus CRC-verified sendback."""
from __future__ import annotations
import csv,json,zipfile,hashlib
from pathlib import Path
from verify_manifest import ROOT,sha,verify
FILES=['physical_window_bounded_clock_tilt_selection.csv',
 'physical_window_cap_constrained_clock_residuals.csv',
 'physical_window_clock_monotonicity.csv',
 'physical_window_jacobi_horizon_refinement.csv',
 'physical_window_finite_extrapolation.csv',
 'physical_window_case_summary.csv',
 'report.json','SCIENTIFIC_REPORT_SERVER.md',
 'clock_tilt_bounded_correction.png','clock_tilt_jacobi_vector_convergence.png',
 'clock_tilt_physical_monotonicity_margin.png']
COUNTS=dict(zip(FILES[:6],[3024,12096,774,2688,168,6]))
FIELDS=dict(n_cases=6,n_physical_local_nodes=108,n_tilt_selection_rows=3024,
 n_bounded_cap_rows=12096,n_monotonicity_rows=774,n_finite_refinement_rows=2688,
 n_finite_extrapolations=168,n_finite_starts=42,n_new_linear_jacobi_ivps=84,
 n_new_nonlinear_ivps=0)

def validate(root=ROOT):
 out=root/'results'
 for f in FILES:
  if not (out/f).is_file() or (out/f).stat().st_size==0:raise RuntimeError('OUTPUT_NOT_FOUND '+f)
 for f,n in COUNTS.items():
  with (out/f).open(newline='') as fd: rows=list(csv.DictReader(fd))
  if len(rows)!=n:raise RuntimeError('OUTPUT_BAD_COUNT '+f+' '+str(len(rows)))
  if any(x['domain']!='physical_window_only' for x in rows):raise RuntimeError('FORMAL_WINDOW_LEAK '+f)
  if 'xi_end' in rows[0] and max(float(x['xi_end']) for x in rows)>25.6+1e-9:raise RuntimeError('HORIZON_OUT_OF_WINDOW')
 report=json.loads((out/'report.json').read_text())
 for key,n in FIELDS.items():
  if report.get(key)!=n:raise RuntimeError('REPORT_CARDINALITY '+key)
 if report['max_finite_endpoint']>25.6+1e-9:raise RuntimeError('REPORT_FORMAL_XI')
 return {'results/'+f:sha(out/f) for f in FILES}

def package(root=ROOT):
 n=verify(root)
 result=validate(root)
 (root/'OUTPUT_MANIFEST.json').write_text(json.dumps(dict(schema='SHA256-relative-files-v1',files=result),indent=2,sort_keys=True)+'\n')
 verify(root,'OUTPUT_MANIFEST.json')
 source=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
 keys=sorted(set(source)|set(result)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'})
 dest=root.parent/(root.name+'_server_sendback.zip')
 with zipfile.ZipFile(dest,'w',allowZip64=True) as z:
  for rel in keys:
   fn=root/rel
   if not fn.is_file():raise RuntimeError('ARCHIVE_ENTRY_MISSING '+rel)
   z.write(fn,root.name+'/'+rel,compress_type=zipfile.ZIP_STORED if rel.endswith(('.zip','.png','.npz')) else zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(dest) as z:
  if z.testzip():raise RuntimeError('SENDBACK_CRC_FAILURE')
  if set(z.namelist())!={root.name+'/'+k for k in keys}:raise RuntimeError('ZIP_INTERNAL_ROOT_FAILURE')
  for rel,expected in result.items():
   if hashlib.sha256(z.read(root.name+'/'+rel)).hexdigest()!=expected:raise RuntimeError('OUTPUT_HASH_FAILURE '+rel)
 print('V1854H_SENDBACK_PACKAGE_PASS',n,'sources',len(result),'outputs',flush=True)
 return dest
if __name__=='__main__':package()
