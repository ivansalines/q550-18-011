#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
for rel,h in manifest.items():
    path=root/rel
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=h:
        raise RuntimeError('SOURCE_MANIFEST_BREACH '+rel)
print('SOURCE_MANIFEST_PASS',len(manifest),'files',flush=True)
