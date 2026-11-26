#!/usr/bin/env python3
import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
items=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
for path,sha in items.items():
    f=root/path
    if not f.is_file():raise RuntimeError('MISSING_SOURCE '+path)
    with f.open('rb') as h:digest=hashlib.file_digest(h,'sha256').hexdigest()
    if digest!=sha:raise RuntimeError('SOURCE_MANIFEST_BREACH '+path)
print('SOURCE_MANIFEST_PASS',len(items),'files')
