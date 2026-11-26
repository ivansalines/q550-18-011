#!/usr/bin/env python3
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):h.update(block)
    return h.hexdigest()

def check(name):
    p=ROOT/name
    if not p.exists():raise RuntimeError('MANIFEST_MISSING '+name)
    d=json.loads(p.read_text())
    for rel,want in d['files'].items():
        path=ROOT/rel
        if path.is_absolute() and not path.is_relative_to(ROOT):raise RuntimeError('MANIFEST_ESCAPE')
        if not path.exists() or sha(path)!=want:raise RuntimeError('MANIFEST_SHA_MISMATCH '+rel)
    print(name.removesuffix('.json')+'_PASS',len(d['files']),'files',flush=True)

if __name__=='__main__':
    check('SOURCE_MANIFEST.json')
    if '--with-outputs' in sys.argv:check('OUTPUT_MANIFEST.json')
