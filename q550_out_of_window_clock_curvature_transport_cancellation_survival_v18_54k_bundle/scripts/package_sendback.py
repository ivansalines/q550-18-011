#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files=sorted(p for p in (ROOT/'results').rglob('*') if p.is_file())
if not files:raise RuntimeError('MISSING_AUDIT_RESULTS')
manifest={'files':{str(p.relative_to(ROOT)):digest(p) for p in files}}
(ROOT/'OUTPUT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
target=ROOT.parent/(ROOT.name+'_server_sendback.zip')
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for p in sorted((ROOT/'scripts').glob('*'))+sorted((ROOT/'tests').glob('*')):
  if p.is_file() and p.suffix in ('.py','.sh'):z.write(p,ROOT.name+'/'+str(p.relative_to(ROOT)))
 for p in files+[ROOT/'SOURCE_MANIFEST.json',ROOT/'OUTPUT_MANIFEST.json',ROOT/'inputs_config.json',ROOT/'README.md']:
  z.write(p,ROOT.name+'/'+str(p.relative_to(ROOT)))
print('SENDBACK_CREATED',target,'bytes',target.stat().st_size,flush=True)
