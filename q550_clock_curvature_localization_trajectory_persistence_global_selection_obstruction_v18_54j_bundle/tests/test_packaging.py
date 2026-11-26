#!/usr/bin/env python3
"""Test report-to-CSV source hash packaging from synthetic test files.
No real results are modified; the isolated package must have its own root.
"""
from pathlib import Path
import tempfile,sys,json,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import REQUIRED,package,sha

def main():
 with tempfile.TemporaryDirectory(prefix='v1854j_package_synthetic_') as d:
  root=Path(d)/'synthetic_v1854j_bundle';(root/'results').mkdir(parents=True)
  (root/'README.md').write_text('Synthetic fixture not a physical result.\n')
  (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':{'README.md':sha(root/'README.md')}}))
  report={'version':'SYNTHETIC','n_anchor_dense_samples':1, 'n_new_nonlinear_ivps':0,'n_new_linear_jacobi_ivps':0}
  for fn,key in REQUIRED.items():
   path=root/'results'/fn
   if fn=='report.json':path.write_text(json.dumps(report)+'\n')
   elif fn.endswith('.csv'):
    path.write_text('sample,score\nsynthetic,0\n');report[key[0]]=1
   else:path.write_bytes(b'SYNTHETIC_ONLY')
  (root/'results/report.json').write_text(json.dumps(report))
  out=package(root,strict=False)
  from zipfile import ZipFile
  with ZipFile(out) as z:
   assert z.testzip() is None
   assert z.read(root.name+'/SOURCE_MANIFEST.json')
 print('SYNTHETIC_REPORT_MANIFEST_ZIP_PATH_PASS',flush=True)
if __name__=='__main__':main()
