#!/usr/bin/env python3
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
files=json.loads((ROOT/'FIX1_SOURCE_MANIFEST.json').read_text())['files']
for rel,h in files.items():
    actual=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
    if actual!=h:raise RuntimeError('FIX1_PATCH_MANIFEST_MISMATCH '+rel)
print('FIX1_PATCH_MANIFEST_PASS',len(files),'files',flush=True)
