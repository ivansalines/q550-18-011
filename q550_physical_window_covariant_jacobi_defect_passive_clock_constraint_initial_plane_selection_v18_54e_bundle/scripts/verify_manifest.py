#!/usr/bin/env python3
"""Strict source audit; never silently ignores missing entries."""
import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
for rel,expected in manifest.items():
    f=root/rel
    if not f.is_file():raise RuntimeError('SOURCE_MISSING '+rel)
    with f.open('rb') as r:got=hashlib.file_digest(r,'sha256').hexdigest()
    if expected!=got:raise RuntimeError('SOURCE_MANIFEST_BREACH '+rel)
print('SOURCE_MANIFEST_PASS',len(manifest),'files',flush=True)
