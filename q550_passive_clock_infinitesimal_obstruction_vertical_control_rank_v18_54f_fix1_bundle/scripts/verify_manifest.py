#!/usr/bin/env python3
"""Verify all SHA-256 entries without changing the bundle."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def verify(root,filename):
    man=json.loads((root/filename).read_text())['files']
    if not man:raise RuntimeError('EMPTY_MANIFEST '+filename)
    for rel,expected in man.items():
        p=root/rel
        if not p.is_file() or sha(p)!=expected:raise RuntimeError('MANIFEST_FAILURE '+str(p))
    return len(man)
if __name__=='__main__':
    print('SOURCE_MANIFEST_PASS',verify(ROOT,'SOURCE_MANIFEST.json'),'files',flush=True)
    if '--with-outputs' in sys.argv:
        print('OUTPUT_MANIFEST_PASS',verify(ROOT,'OUTPUT_MANIFEST.json'),'files',flush=True)
