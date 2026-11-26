#!/usr/bin/env python3
"""Package original scripts, authenticated parent and actual outputs; safe pathlib handling."""
from pathlib import Path
import hashlib,json,zipfile
root=Path(__file__).resolve().parents[1]
outdir=root/'results';outdir.mkdir(exist_ok=True)
needed=['report.json','SCIENTIFIC_REPORT_SERVER.md','variational_force_balance.csv','variational_lift_comparison.csv','variational_case_summary.csv','variational_lift_generators_5d.npz','variational_lift_comparison.png','variational_nonpotential_curl.png']
for name in needed:
    if not(outdir/name).is_file():raise RuntimeError('INCOMPLETE_SENDBACK '+name)
files={}
for f in sorted(outdir.iterdir()):
    if f.is_file() and f.name!='OUTPUT_MANIFEST.json':
        with f.open('rb') as h:files[str(Path('results')/f.name)]=hashlib.file_digest(h,'sha256').hexdigest()
(root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':files},indent=2)+'\n')
target=root.parent/(root.name+'_server_sendback.zip')
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as z:
    for f in sorted(root.rglob('*')):
        if f.is_file():
            if f==target:continue
            z.write(f,arcname=str(Path(root.name)/f.relative_to(root)))
with zipfile.ZipFile(target) as z:
    bad=z.testzip()
    if bad:raise RuntimeError('SENDBACK_CRC_BREACH '+bad)
    prefix=root.name+'/'
    for rel,digest in files.items():
        with z.open(prefix+rel) as f:
            h=hashlib.sha256()
            for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
        if h.hexdigest()!=digest:raise RuntimeError('SENDBACK_OUTPUT_MISMATCH '+rel)
print('V1854C_SENDBACK_PACKAGE_PASS',target.name,'OUTPUT_FILES',len(files),flush=True)
