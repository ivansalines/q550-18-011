#!/usr/bin/env python3
import tempfile,zipfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'root';(p/'results').mkdir(parents=True)
 f=p/'results'/'test.csv';f.write_text('a,b\n1,2\n')
 out=Path(tmp)/'fixture.zip'
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for q in p.rglob('*'):
   if q.is_file():z.write(q,arcname=str(Path(p.name)/q.relative_to(p)))
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  assert z.read('root/results/test.csv')==f.read_bytes()
print('SYNTHETIC_PATHLIB_SENDBACK_PACKAGING_PASS')
