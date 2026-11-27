#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parents[1]
for rel,digest in json.loads((root/'SOURCE_MANIFEST.json').read_text())['files'].items():
 p=root/rel
 if not p.is_file() or hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=digest:raise SystemExit('MANIFEST_FAIL '+rel)
print('V1854L_SOURCE_MANIFEST_PASS')
if '--with-outputs' in sys.argv:
 for rel,digest in json.loads((root/'OUTPUT_MANIFEST.json').read_text())['files'].items():
  p=root/rel
  if not p.is_file() or hashlib.file_digest(p.open('rb'),'sha256').hexdigest()!=digest:raise SystemExit('OUTPUT_FAIL '+rel)
 print('V1854L_OUTPUT_MANIFEST_PASS')
