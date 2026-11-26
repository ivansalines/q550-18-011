#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
files=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())['files']
for rel,sha in files.items():
    p=ROOT/rel
    if not p.is_file():raise RuntimeError('SOURCE_MISSING '+rel)
    with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    if h!=sha:raise RuntimeError('SOURCE_HASH_FAIL '+rel)
print('SOURCE_MANIFEST_PASS',len(files),'files',flush=True)
