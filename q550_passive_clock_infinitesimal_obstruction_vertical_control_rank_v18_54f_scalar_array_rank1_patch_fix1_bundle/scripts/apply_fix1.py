#!/usr/bin/env python3
"""Authenticated, atomic, non-destructive v18.54f rank-one NumPy scalar fix."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, tempfile
from pathlib import Path

PATCH_ROOT=Path(__file__).resolve().parents[1]
BASE=PATCH_ROOT.parent/'q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_bundle'
FIXED=PATCH_ROOT.parent/'q550_passive_clock_infinitesimal_obstruction_vertical_control_rank_v18_54f_fix1_bundle'
TARGET='scripts/control_geometry.py'
ORIGINAL_SHA='6542c276ec300b74758bd5b68e87dba960cc3ce9b2e71c2e6ab94bf63633659a'
OLD='K=-g.T@b/float(g@g.T)'
NEW='K=-g.T@b/float((g@g.T).item())'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()

def verify(root):
    man=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
    for rel,digest in man.items():
        if sha(root/rel)!=digest:raise RuntimeError('SOURCE_MANIFEST_MISMATCH '+str(root/rel))
    return len(man)

def patch():
    if not BASE.is_dir():raise RuntimeError('ORIGINAL_BUNDLE_DIRECTORY_NOT_FOUND '+str(BASE))
    n=verify(BASE)
    if sha(BASE/TARGET)!=ORIGINAL_SHA:raise RuntimeError('ORIGINAL_TARGET_HASH_MISMATCH')
    # Idempotent: validate existing fixed copy without changing it.
    if FIXED.exists():
        if not FIXED.is_dir():raise RuntimeError('FIXED_PATH_NOT_A_DIRECTORY')
        count=verify(FIXED)
        if NEW not in (FIXED/TARGET).read_text() or OLD in (FIXED/TARGET).read_text():
            raise RuntimeError('FIXED_SCRIPT_CONTENT_MISMATCH')
        print('FIX1_EXISTING_FIXED_TREE_VERIFIED',count, FIXED,flush=True)
        return FIXED
    staging=Path(tempfile.mkdtemp(prefix='.v1854f_fix1_staging_',dir=PATCH_ROOT.parent))
    try:
        source=json.loads((BASE/'SOURCE_MANIFEST.json').read_text())
        for rel in source['files']:
            dest=staging/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(BASE/rel,dest)
        # Explicitly separate the new file from the immutable original.
        code=(staging/TARGET).read_text()
        if code.count(OLD)!=1:raise RuntimeError('PATCH_MATCH_COUNT_NOT_ONE')
        (staging/TARGET).write_text(code.replace(OLD,NEW),encoding='utf8')
        source['files'][TARGET]=sha(staging/TARGET)
        provenance={'fix':'v18.54f-scalar-array-rank1-fix1',
                    'original_root':BASE.name,
                    'original_SOURCE_MANIFEST_sha256':sha(BASE/'SOURCE_MANIFEST.json'),
                    'original_control_geometry_sha256':ORIGINAL_SHA,
                    'new_control_geometry_sha256':source['files'][TARGET],
                    'change':'float(g@g.T) -> float((g@g.T).item())',
                    'physics_changed':False,
                    'numerical_audit_results_inherited':False}
        (staging/'FIX1_PROVENANCE.json').write_text(json.dumps(provenance,indent=2,sort_keys=True)+'\n')
        source['files']['FIX1_PROVENANCE.json']=sha(staging/'FIX1_PROVENANCE.json')
        (staging/'SOURCE_MANIFEST.json').write_text(json.dumps(source,indent=2,sort_keys=True)+'\n')
        verify(staging)
        staging.rename(FIXED)
    finally:
        if staging.exists():shutil.rmtree(staging)
    print('FIX1_CREATED_IMMUTABLE_ORIGINAL_PRESERVED',n,'old sources',len(source['files']),'fixed sources',FIXED,flush=True)
    return FIXED

if __name__=='__main__':patch()
