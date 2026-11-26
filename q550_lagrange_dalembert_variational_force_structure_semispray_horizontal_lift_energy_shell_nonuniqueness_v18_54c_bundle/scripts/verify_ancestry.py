#!/usr/bin/env python3
"""Check only the immediate parent; the runtime loads and validates its ancestry."""
import json,hashlib,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1];c=json.loads((root/'inputs_config.json').read_text())
p=root/'inputs'/c['parent_b_filename']
with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
if sha!=c['parent_b_sha256']:raise RuntimeError('PARENT_B_SHA_CHANGED')
with zipfile.ZipFile(p) as z:
    bad=z.testzip()
    if bad:raise RuntimeError('PARENT_B_CRC_BREACH '+bad)
    roots={x.split('/')[0] for x in z.namelist() if '/' in x}
    if len(roots)!=1:raise RuntimeError('PARENT_B_ROOT_NOT_UNIQUE')
    pre=next(iter(roots))+'/'
    counts={}
    for m in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
        files=json.loads(z.read(pre+m))['files'];counts[m]=len(files)
        for rel,expected in files.items():
            with z.open(pre+rel) as f:
                h=hashlib.sha256()
                for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
            if h.hexdigest()!=expected:raise RuntimeError('PARENT_B_MANIFEST_BREACH '+rel)
    report=json.loads(z.read(pre+'results/report.json'))
    assert report['n_analytic_lift_points']==3294 and report['n_finite_horizon_rows']==120
print('PARENT_V1854B_AUTHENTICATED',counts,flush=True)
