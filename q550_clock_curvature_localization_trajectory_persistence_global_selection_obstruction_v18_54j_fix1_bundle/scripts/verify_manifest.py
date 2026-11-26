#!/usr/bin/env python3
import sys,json
from pathlib import Path
from package_sendback import sha
ROOT=Path(__file__).resolve().parents[1]
for n in (['SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'] if '--with-outputs' in sys.argv else ['SOURCE_MANIFEST.json']):
 d=json.loads((ROOT/n).read_text())['files']
 for rel,expect in d.items():
  p=ROOT/rel
  if Path(rel).is_absolute() or '..' in Path(rel).parts:raise RuntimeError('UNSAFE_MANIFEST_PATH')
  if not p.is_file() or sha(p)!=expect:raise RuntimeError('FILE_SHA_FAILURE '+rel)
 print(n.removesuffix('.json')+'_PASS',len(d),'files',flush=True)
