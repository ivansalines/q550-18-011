#!/usr/bin/env python3
"""Test report/CSV output cardinalities and missing-file failure independently."""
from __future__ import annotations
from pathlib import Path
import csv,importlib.util,json,sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import FILES,COUNTS,FIELDS,validate,package
from verify_manifest import sha

def check():
 with tempfile.TemporaryDirectory(prefix='q550h_packtest_') as d:
  root=Path(d);o=root/'results';o.mkdir()
  for name,n in COUNTS.items():
   with (o/name).open('w',newline='') as f:
    w=csv.writer(f);w.writerow(('domain','xi_end'))
    for _ in range(n):w.writerow(('physical_window_only',25.58))
  for name in FILES:
   if name not in COUNTS and name not in ('report.json','SCIENTIFIC_REPORT_SERVER.md'):
    (o/name).write_bytes(b'fixture\n')
  (o/'SCIENTIFIC_REPORT_SERVER.md').write_text('# Synthetic test\n')
  (o/'report.json').write_text(json.dumps({**FIELDS,'max_finite_endpoint':25.58}))
  assert len(validate(root))==len(FILES)
  (root/'source_fixture.txt').write_text('synthetic archival input\n')
  (root/'SOURCE_MANIFEST.json').write_text(json.dumps(dict(schema='SHA256-relative-files-v1',files={'source_fixture.txt':sha(root/'source_fixture.txt')})))
  outzip=package(root)
  import zipfile
  with zipfile.ZipFile(outzip) as z:
   assert z.testzip() is None
   assert z.read(root.name+'/source_fixture.txt')==b'synthetic archival input\n'
   assert root.name+'/results/report.json' in z.namelist()
  outzip.unlink()
  (o/'physical_window_jacobi_horizon_refinement.csv').unlink()
  try:validate(root)
  except RuntimeError as e:assert 'OUTPUT_NOT_FOUND' in str(e)
  else:raise AssertionError('MISSING_OUTPUT_WAS_NOT_DETECTED')
 print('SYNTHETIC_V1854H_COMPLETE_RESULT_REPORT_ZIP_PATH_TEST_PASS',flush=True)
if __name__=='__main__':check()
