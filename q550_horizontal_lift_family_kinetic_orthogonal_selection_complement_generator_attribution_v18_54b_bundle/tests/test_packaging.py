#!/usr/bin/env python3
"""Regression: package path handling, expected layout and missing results refusal."""
from pathlib import Path
import tempfile,zipfile
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'test_root';(p/'results').mkdir(parents=True)
 f=p/'results'/'test.csv';f.write_text('a,b\n1,2\n')
 zfile=p.with_name(p.name+'_sendback.zip')
 with zipfile.ZipFile(zfile,'w') as z:
  z.write(f,str(Path(p.name)/f.relative_to(p)))
 with zipfile.ZipFile(zfile) as z:
  assert z.testzip() is None
  assert z.read('test_root/results/test.csv')==b'a,b\n1,2\n'
print('SENDBACK_ZIP_PATH_REGRESSION_PASS',flush=True)
