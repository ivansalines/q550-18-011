#!/usr/bin/env python3
"""Strict cardinality checks, result manifest, CRC-verified server return bundle."""
from __future__ import annotations
import csv,json,zipfile,hashlib
from pathlib import Path
from verify_manifest import ROOT,sha,verify
FILES=['physical_window_xi_gradient_fd_nodes.csv',
 'physical_window_corrected_bounded_selection.csv',
 'physical_window_corrected_cap_residuals.csv',
 'physical_window_corrected_local_sources.csv',
 'physical_window_corrected_jacobi_vector_limits.csv',
 'physical_window_corrected_finite_extrapolation.csv',
 'physical_window_case_summary.csv','report.json','SCIENTIFIC_REPORT_SERVER.md',
 'clock_xi_gradient_reconciliation_finite_closure.png',
 'clock_xi_gradient_corrected_bounded_selection.png',
 'clock_xi_gradient_independent_fd_validation.png']
COUNTS=dict(zip(FILES[:7],[108,3024,12096,168,2688,168,6]))
FIELDS=dict(n_cases=6,n_physical_nodes=108,n_corrected_selection_rows=3024,n_corrected_cap_rows=12096,
 n_clock_source_rows=168,n_finite_rows_reused=2688,n_corrected_fits=168,n_new_linear_jacobi_ivps=0,n_new_nonlinear_ivps=0)

def validate(root=ROOT):
 out=root/'results'
 for f in FILES:
  if not (out/f).is_file() or (out/f).stat().st_size==0:raise RuntimeError('RESULT_MISSING '+f)
 for f,num in COUNTS.items():
  with (out/f).open(newline='',encoding='utf8') as h:rows=list(csv.DictReader(h))
  if len(rows)!=num:raise RuntimeError('RESULT_WRONG_CARDINALITY '+f+' '+str(len(rows)))
  if any(r.get('domain')!='physical_window_only' for r in rows):raise RuntimeError('FORMAL_ROW '+f)
  for r in rows:
   if float(r.get('xi',13.05))>25.6+1e-9:raise RuntimeError('FORMAL_XI '+f)
   if 'xi_end' in r and float(r['xi_end'])>25.6+1e-9:raise RuntimeError('FORMAL_HORIZON '+f)
 rep=json.loads((out/'report.json').read_text())
 for k,v in FIELDS.items():
  if rep.get(k)!=v:raise RuntimeError('REPORT_WRONG_CARDINALITY '+k)
 if rep.get('max_finite_endpoint',1e9)>25.6+1e-9:raise RuntimeError('REPORT_FORMAL_HORIZON')
 if rep['original_h_jacobi_vectors_unchanged'] is not True:raise RuntimeError('H_JACOBI_CHANGE_DECLARED')
 return {'results/'+fn:sha(out/fn) for fn in FILES}

def package(root=ROOT):
 n=verify(root)
 results=validate(root)
 (root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'schema':'SHA256-relative-files-v1','files':results},indent=2,sort_keys=True)+'\n')
 verify(root,'OUTPUT_MANIFEST.json')
 source=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
 entries=sorted(set(source)|set(results)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'})
 dest=root.parent/(root.name+'_server_sendback.zip')
 with zipfile.ZipFile(dest,'w',allowZip64=True) as z:
  for rel in entries:
   file=root/rel
   if not file.is_file():raise RuntimeError('FILE_NOT_PACKAGED '+rel)
   z.write(file,root.name+'/'+rel,
    compress_type=zipfile.ZIP_STORED if rel.endswith(('.zip','.png','.npz')) else zipfile.ZIP_DEFLATED,
    compresslevel=6)
 with zipfile.ZipFile(dest) as z:
  if z.testzip() is not None:raise RuntimeError('SENDBACK_CRC_BAD')
  if set(z.namelist())!={root.name+'/'+e for e in entries}:raise RuntimeError('SENDBACK_ROOT_MISMATCH')
  for rel,expected in results.items():
   if hashlib.sha256(z.read(root.name+'/'+rel)).hexdigest()!=expected:raise RuntimeError('SENDBACK_RESULT_SHA '+rel)
 print('V1854HR1_SENDBACK_PACKAGE_PASS',n,'sources',len(results),'results',flush=True)
 return dest
if __name__=='__main__':package()
