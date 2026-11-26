#!/usr/bin/env python3
"""Verify v18.53z authenticated server sendback and all indexed file hashes."""
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
P=ROOT/'inputs'/CFG['parent_z_filename']
sha=lambda b:hashlib.sha256(b).hexdigest()

def check():
    if not P.is_file():raise RuntimeError('PARENT_Z_MISSING '+str(P))
    if sha(P.read_bytes())!=CFG['parent_z_sha256']:raise RuntimeError('PARENT_Z_HASH_MISMATCH')
    with zipfile.ZipFile(P) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('PARENT_Z_CRC_BREACH '+bad)
        roots={v.split('/')[0] for v in z.namelist() if '/' in v}
        if len(roots)!=1:raise RuntimeError('PARENT_Z_ROOT_AMBIGUOUS')
        root=next(iter(roots))+'/'
        count={}
        for mf in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            files=json.loads(z.read(root+mf))['files']
            for rel,digest in files.items():
                if sha(z.read(root+rel))!=digest: raise RuntimeError('PARENT_Z_MANIFEST_BREACH '+rel)
            count[mf]=len(files)
        r=json.loads(z.read(root+'results/report.json'))
        if (r.get('n_historical_paths'),r.get('n_transport_rows'))!=(204,1224):
            raise RuntimeError('PARENT_Z_WRONG_REPORT')
        if 'TRACE_CONDITIONED_11D_TANGENT' not in r.get('scientific_decision',''):
            raise RuntimeError('PARENT_Z_WRONG_CLASSIFICATION')
        print('AUTHENTIC_V1853Z_PARENT_PASS',count,flush=True)
        return dict(counts=count, scientific_decision=r['scientific_decision'],root=root)

if __name__=='__main__':check()
