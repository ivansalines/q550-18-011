#!/usr/bin/env python3
import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
items=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
for rel,expected in items.items():
    p=root/rel
    if not p.is_file():raise RuntimeError('MISSING_SOURCE '+rel)
    with p.open('rb') as f:got=hashlib.file_digest(f,'sha256').hexdigest()
    if expected!=got:raise RuntimeError('SOURCE_HASH_MISMATCH '+rel)
print('SOURCE_MANIFEST_PASS',len(items),'files',flush=True)
