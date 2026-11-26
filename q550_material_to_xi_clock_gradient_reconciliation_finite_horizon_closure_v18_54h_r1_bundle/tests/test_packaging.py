#!/usr/bin/env python3
"""Test final shape, hash/corruption detection and archive paths with synthetic data."""
from __future__ import annotations
import csv,hashlib,json,sys,tempfile,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import COUNTS,FILES,FIELDS,validate,package
from verify_manifest import sha

def check():
 with tempfile.TemporaryDirectory(prefix='v1854hr1_pack_') as tmp:
  root=Path(tmp)/'synthetic_fixture_bundle';root.mkdir();out=root/'results';out.mkdir()
  for fn,num in COUNTS.items():
   with (out/fn).open('w',newline='') as f:
    w=csv.writer(f);w.writerow(('xi','xi_end','domain'))
    for k in range(num):w.writerow((13.05,25.58,'physical_window_only'))
  for fn in FILES:
   if fn in COUNTS or fn=='report.json':continue
   (out/fn).write_bytes(b'REGULATED_TEST_FIXTURE\n')
  (out/'report.json').write_text(json.dumps({**FIELDS,'original_h_jacobi_vectors_unchanged':True,'max_finite_endpoint':25.58})+'\n')
  a=root/'original_parent_fixture.txt';a.write_text('immutable parent\n')
  (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':{'original_parent_fixture.txt':sha(a)}}))
  zpath=package(root)
  with zipfile.ZipFile(zpath) as z:
   assert z.testzip() is None
   assert z.read(root.name+'/original_parent_fixture.txt')==b'immutable parent\n'
   assert root.name+'/results/report.json' in z.namelist()
  zpath.unlink()
  (out/'physical_window_corrected_finite_extrapolation.csv').unlink()
  try:validate(root)
  except RuntimeError as e:assert 'RESULT_MISSING' in str(e)
  else:raise AssertionError('MISSED_INCOMPLETE_RESULT')
 print('SYNTHETIC_FULL_SEND_BACK_AND_FAIL_CLOSED_TEST_PASS',flush=True)
if __name__=='__main__':check()
