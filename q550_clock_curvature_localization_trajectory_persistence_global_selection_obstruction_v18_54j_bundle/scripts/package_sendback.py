#!/usr/bin/env python3
"""Strict v18.54j sendback construction from source + generated output."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,csv,zipfile
ROOT=Path(__file__).resolve().parents[1]
REQUIRED={
 'physical_anchor_dense_curvature_persistence.csv':('n_dense_single_rows',),
 'physical_anchor_localized_width_summary.csv':('n_width_summary',),
 'physical_window_six_case_transfer.csv':('n_six_case_transfer_rows',),
 'physical_anchor_stitched_clock_fit_and_holdout.csv':('n_stitched_fits',),
 'physical_anchor_stitched_clock_samples.csv':('n_stitched_sample_rows',),
 'independent_bump_gradient_hessian_fd.csv':('n_independent_fd_checks',),
 'report.json':None,'SCIENTIFIC_REPORT_SERVER.md':None,
 'single_anchor_curvature_persistence.png':None,
 'curvature_persistence_width_scaling.png':None,
 'stitched_clock_holdout.png':None}

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()

def package(root=ROOT,strict=True):
 root=Path(root)
 src=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
 for name,h in src.items():
  if '..' in Path(name).parts or Path(name).is_absolute():raise RuntimeError('SOURCE_UNSAFE_PATH')
  if not (root/name).is_file() or sha(root/name)!=h:raise RuntimeError('SOURCE_HASH_FAILURE '+name)
 report=json.loads((root/'results/report.json').read_text())
 if strict:
  cfg=json.loads((root/'inputs_config.json').read_text())
  if report['version']!='Q550-v18.54j' or report['n_anchor_dense_samples']!=cfg['anchor_samples']:
   raise RuntimeError('REPORT_INCONSISTENT')
  if report.get('n_new_nonlinear_ivps')!=0 or report.get('n_new_linear_jacobi_ivps')!=0:raise RuntimeError('UNEXPECTED_NEW_IVPS')
 out={}
 for fn,key in REQUIRED.items():
  p=root/'results'/fn
  if not p.is_file():raise RuntimeError('OUTPUT_MISSING '+fn)
  if key and strict:
   with p.open(newline='',encoding='utf8') as f:
    n=sum(1 for row in csv.DictReader(f))
   if n!=report[key[0]]:raise RuntimeError('OUTPUT_CARDINALITY '+fn+':'+str(n))
  out['results/'+fn]=sha(p)
 (root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':out,'source_manifest_sha256':sha(root/'SOURCE_MANIFEST.json')},indent=2)+'\n')
 fn=root.parent/(root.name+'_server_sendback.zip')
 with zipfile.ZipFile(fn,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
  for n in sorted(set(src)|set(out)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'}):z.write(root/n,arcname=root.name+'/'+n)
 with zipfile.ZipFile(fn) as z:
  if z.testzip():raise RuntimeError('PACKAGE_CRC_ERROR')
  if len(z.namelist())!=len(src)+len(out)+2:raise RuntimeError('ZIP_CARDINALITY_ERROR')
 print('V1854J_SENDBACK_PACKAGE_PASS',len(src),'sources',len(out),'outputs',flush=True)
 print('V1854J_SENDBACK_PATH',fn,flush=True)
 return fn
if __name__=='__main__':package()
