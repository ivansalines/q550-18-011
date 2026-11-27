#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parents[1]
for mf in ('SOURCE_MANIFEST.json', 'OUTPUT_MANIFEST.json' if '--with-outputs' in sys.argv else None):
 if mf is None:continue
 for rel,expected in json.loads((root/mf).read_text())['files'].items():
  p=root/rel
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise SystemExit('MANIFEST_FAIL '+rel)
 print('V1854M_'+('SOURCE' if mf.startswith('SOURCE') else 'OUTPUT')+'_MANIFEST_PASS')
