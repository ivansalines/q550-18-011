#!/usr/bin/env python3
"""Verify the complete frozen source genealogy, without hidden cwd dependencies."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def verify(root=ROOT,which='SOURCE_MANIFEST.json'):
 m=json.loads((root/which).read_text())['files']
 for rel,h in m.items():
  if rel.startswith('/') or '..' in Path(rel).parts:raise RuntimeError('UNSAFE_MANIFEST_PATH')
  if not (root/rel).is_file():raise RuntimeError('MISSING_FILE '+rel)
  if sha(root/rel)!=h:raise RuntimeError('HASH_MISMATCH '+rel)
 return len(m)
if __name__=='__main__':
 n=verify()
 print('SOURCE_MANIFEST_PASS',n,'files',flush=True)
 if '--with-outputs' in sys.argv:
  print('OUTPUT_MANIFEST_PASS',verify(which='OUTPUT_MANIFEST.json'),'files',flush=True)
