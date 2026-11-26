#!/usr/bin/env python3
"""Authenticate parent v18.54a (ZIP, manifests, report) before any audit."""
from pathlib import Path
import zipfile,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
p=ROOT/'inputs'/CFG['parent_a_filename']
if not p.is_file():raise RuntimeError('PARENT_A_MISSING')
with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
if sha!=CFG['parent_a_sha256']:raise RuntimeError('PARENT_A_SHA_MISMATCH')
with zipfile.ZipFile(p) as z:
    bad=z.testzip()
    if bad:raise RuntimeError('PARENT_A_CRC_BREACH '+bad)
    roots={n.split('/')[0] for n in z.namelist() if '/' in n}
    if len(roots)!=1:raise RuntimeError('PARENT_A_AMBIGUOUS_ROOT')
    root=next(iter(roots))+'/'
    counts={}
    for m in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
        entries=json.loads(z.read(root+m))['files']
        for rel,sha in entries.items():
            with z.open(root+rel) as f:
                h=hashlib.sha256()
                for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
                if h.hexdigest()!=sha:raise RuntimeError('PARENT_A_FILE_MISMATCH '+rel)
        counts[m]=len(entries)
    report=json.loads(z.read(root+'results/report.json'))
    if report.get('n_lift_cases')!=12 or report.get('n_horizon_rows')!=72:
        raise RuntimeError('PARENT_A_WRONG_SCIENCE')
print('PARENT_V1854A_AUTHENTICATED',counts,flush=True)
