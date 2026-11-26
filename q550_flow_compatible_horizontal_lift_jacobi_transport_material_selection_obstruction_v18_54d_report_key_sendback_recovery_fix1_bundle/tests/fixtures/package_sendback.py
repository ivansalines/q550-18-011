#!/usr/bin/env python3
"""Package complete outputs; input parent retained in ZIP unchanged."""
from pathlib import Path
import csv,json,hashlib,zipfile
import numpy as np
root=Path(__file__).resolve().parents[1];out=root/'results'
needed=['report.json','SCIENTIFIC_REPORT_SERVER.md',
 'flow_local_horizontal_defects.csv','flow_finite_horizon_jacobi_defects.csv',
 'flow_case_lift_summary.csv','flow_model_trace_consistency.csv',
 'flow_passive_covariance.csv','flow_horizontal_matrices_11d.npz',
 'flow_local_generator_by_lift.png']
needed += ['flow_jacobi_obstruction_'+tag+'.png' for tag in (
 'original__shared','original__original','original__autonomous',
 'autonomous__shared','autonomous__original','autonomous__autonomous')]
for name in needed:
 if not(out/name).is_file():raise RuntimeError('SENDBACK_MISSING '+name)
with (out/'report.json').open() as f:report=json.load(f)
if report.get('n_local_rows')!=2196 or report.get('n_finite_rows')!=1872:
 raise RuntimeError('SENDBACK_SCIENTIFIC_RESULTS_INCOMPLETE')
for file,n in [('flow_local_horizontal_defects.csv',2196),('flow_finite_horizon_jacobi_defects.csv',1872),
               ('flow_case_lift_summary.csv',36),('flow_model_trace_consistency.csv',366)]:
 with (out/file).open(newline='',encoding='utf8') as f:
  observed=sum(1 for _ in csv.DictReader(f))
 if observed!=n:raise RuntimeError('SENDBACK_ROWS_INVALID '+file+' '+str(observed))
with np.load(out/'flow_horizontal_matrices_11d.npz',allow_pickle=False) as mat:
 for tag in ('original__shared','original__original','original__autonomous',
            'autonomous__shared','autonomous__original','autonomous__autonomous'):
  if mat[tag+'__local_Ctrace'].shape!=(61,6,11,5):
   raise RuntimeError('SENDBACK_LOCAL_MATRICES_MISSING '+tag)
  if mat[tag+'__finite_delta'].shape!=(13*4*6,11,5):
   raise RuntimeError('SENDBACK_FINITE_MATRICES_MISSING '+tag)
files={}
for name in needed:
 p=out/name
 with p.open('rb') as f:files['results/'+name]=hashlib.file_digest(f,'sha256').hexdigest()
(root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':files},indent=2)+'\n',encoding='utf8')
zip_path=root.parent/(root.name+'_server_sendback.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for p in sorted(root.rglob('*')):
  if p.is_file() and p.suffix!='.pyc' and '__pycache__' not in p.parts:
   z.write(p,arcname=str(Path(root.name)/p.relative_to(root)))
with zipfile.ZipFile(zip_path) as z:
 if z.testzip() is not None:raise RuntimeError('SENDBACK_ZIP_CRC_BREACH')
 pref=root.name+'/'
 for rel,h in files.items():
  got=hashlib.sha256(z.read(pref+rel)).hexdigest()
  if h!=got:raise RuntimeError('SENDBACK_OUTPUT_SHA_BREACH '+rel)
print('V1854D_SENDBACK_PACKAGE_PASS',len(files),'output entries',zip_path,flush=True)
