#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def verify(root=ROOT,manifest='SOURCE_MANIFEST.json'):
 m=json.loads((root/manifest).read_text())['files']
 for name,expected in m.items():
  if name.startswith('/') or '..' in Path(name).parts:raise RuntimeError('MANIFEST_UNSAFE')
  p=root/name
  if not p.is_file() or sha(p)!=expected:raise RuntimeError('MANIFEST_MISMATCH '+name)
 print(manifest+'_PASS',len(m),'files',flush=True)
 return len(m)
if __name__=='__main__':
 verify()
 if '--with-outputs' in sys.argv:verify(ROOT,'OUTPUT_MANIFEST.json')
