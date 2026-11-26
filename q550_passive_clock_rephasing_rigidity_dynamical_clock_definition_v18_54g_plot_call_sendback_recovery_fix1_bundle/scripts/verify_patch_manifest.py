#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parents[1]
data=json.loads((p/'SOURCE_MANIFEST.json').read_text())['files']
for rel,h in data.items():
    f=p/rel
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise RuntimeError('PATCH_HASH_FAIL '+rel)
print('FIX1_PATCH_SOURCE_MANIFEST_PASS',len(data),'files')
