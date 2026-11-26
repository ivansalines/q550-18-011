#!/usr/bin/env python3
"""Package result trees safely; do not alter the original ancestor."""
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'; OUT.mkdir(parents=True,exist_ok=True)
manifest={}
for p in sorted(OUT.rglob('*')):
    if p.is_file() and p.name!='OUTPUT_MANIFEST.json':
        manifest[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
if not manifest or 'results/report.json' not in manifest:
    raise RuntimeError('SCIENCE_RESULTS_NOT_COMPLETE__NO_SENDBACK')
(ROOT/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':manifest},indent=2)+'\n')
p=ROOT.with_name(ROOT.name+'_server_sendback.zip')
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
    for f in sorted(ROOT.rglob('*')):
        if not f.is_file() or f==p:continue
        rel=f.relative_to(ROOT)
        # Parent zip is already compressed, don't waste time recompressing.
        z.write(f, str(Path(ROOT.name)/rel), compress_type=zipfile.ZIP_STORED if f.suffix=='.zip' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(p) as z:
    err=z.testzip()
    if err: raise RuntimeError('SENDBACK_CRC_FAIL '+err)
    prefix=ROOT.name+'/'
    for rel,digest in manifest.items():
        if hashlib.sha256(z.read(prefix+rel)).hexdigest()!=digest:
            raise RuntimeError('SENDBACK_HASH_BREACH '+rel)
print('SENDBACK_PACKAGED',p,'OUTPUTS',len(manifest),flush=True)
