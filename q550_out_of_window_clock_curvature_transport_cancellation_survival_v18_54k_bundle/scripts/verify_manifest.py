#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
for name in (['SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'] if '--with-outputs' in sys.argv else ['SOURCE_MANIFEST.json']):
 mf=ROOT/name
 if not mf.exists():raise RuntimeError('MISSING_MANIFEST '+name)
 files=json.loads(mf.read_text())['files']
 for rel,expected in files.items():
  path=ROOT/rel
  if path.resolve().is_relative_to(ROOT.resolve()) is False or not path.is_file():raise RuntimeError('UNSAFE_OR_MISSING '+rel)
  h=hashlib.sha256()
  with path.open('rb') as f:
   for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
  if h.hexdigest()!=expected:raise RuntimeError('SHA_MISMATCH '+rel)
 print(name,'PASS',len(files),flush=True)
