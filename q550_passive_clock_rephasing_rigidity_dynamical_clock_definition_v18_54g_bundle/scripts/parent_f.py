#!/usr/bin/env python3
"""Authenticate v18.54f Fix1 sendback and its full nested model genealogy."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,shutil,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())

def sha_stream(fd):
    h=hashlib.sha256()
    for b in iter(lambda:fd.read(2**20),b''):h.update(b)
    return h.hexdigest()

def parent(stack):
    archive=ROOT/'inputs'/CFG['parent_f_filename']
    with archive.open('rb') as f:actual=sha_stream(f)
    if actual!=CFG['parent_f_sha256']:
        raise RuntimeError('PARENT_F_FIX1_SHA_MISMATCH')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_1854g_parent_')))
    with zipfile.ZipFile(archive) as z:
        if z.testzip():raise RuntimeError('PARENT_F_FIX1_CRC_FAIL')
        names=z.namelist();roots={x.split('/')[0] for x in names}
        if len(roots)!=1:raise RuntimeError('PARENT_F_FIX1_INVALID_ROOT')
        root=next(iter(roots));prefix=root+'/'
        tallies={}
        for label in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            paths=json.loads(z.read(prefix+label))['files']
            for rel,expected in paths.items():
                with z.open(prefix+rel) as fd: got=sha_stream(fd)
                if got!=expected:raise RuntimeError('PARENT_F_MANIFEST_FAIL '+rel)
            tallies[label]=len(paths)
        if tallies!={'SOURCE_MANIFEST.json':16,'OUTPUT_MANIFEST.json':9}:
            raise RuntimeError('PARENT_F_MANIFEST_COUNTS '+str(tallies))
        report=json.loads(z.read(prefix+'results/report.json'))
        if not (report['n_physical_local_nodes']==108 and report['n_rank_zero_nodes']==108 and
                report['n_reused_jacobi_maps']==168 and report['n_new_jacobi_ivps']==0):
            raise RuntimeError('PARENT_F_REPORTED_RESULTS_INVALID')
        # Extract only authenticated manifest records (includes the nested e parent).
        rels=set(json.loads(z.read(prefix+'SOURCE_MANIFEST.json'))['files'])
        rels.update(json.loads(z.read(prefix+'OUTPUT_MANIFEST.json'))['files'])
        for rel in sorted(rels):
            if rel.startswith('/') or '..' in Path(rel).parts:raise RuntimeError('ARCHIVE_PATH_UNSAFE')
            outfile=temp/root/rel;outfile.parent.mkdir(parents=True,exist_ok=True)
            with z.open(prefix+rel) as src,outfile.open('wb') as dst:
                shutil.copyfileobj(src,dst,2**20)
    ptemp=temp/root
    sys.path.insert(0,str(ptemp/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_1854g_f_bridge',ptemp/'scripts/parent_bridge.py')
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    e=mod.load_parent_e(stack)
    with (ptemp/'results/physical_window_vertical_control_rank.csv').open(newline='') as fd:
        frows=list(csv.DictReader(fd))
    with (ptemp/'results/physical_window_six_lift_clock_invariance.csv').open(newline='') as fd:
        lifts=list(csv.DictReader(fd))
    with (ptemp/'results/physical_window_finite_clock_jacobi.csv').open(newline='') as fd:
        f_finite=list(csv.DictReader(fd))
    with np.load(ptemp/'results/physical_window_clock_control_matrices.npz',allow_pickle=False) as zz:
        mats={k:np.array(zz[k]) for k in zz.files}
    if len(frows)!=108 or len(lifts)!=648 or len(f_finite)!=1176:raise RuntimeError('PARENT_F_ROW_COUNTS')
    tags=sorted(e['traces'])
    if len(tags)!=6:raise RuntimeError('PARENT_F_CASES')
    for case in tags:
        if mats[case+'__clock_source_rows'].shape!=(18,5):
            raise RuntimeError('PARENT_F_SOURCE_SHAPE '+case)
    print('AUTHENTIC_V1854F_FIX1_PARENT_PASS',tallies,'FULL_GENEALOGY',len(e['ancestor']),flush=True)
    e.update(f_report=report,f_rows=frows,f_lifts=lifts,f_finite=f_finite,f_matrices=mats,
             ancestor=dict(parent_f=tallies,**e['ancestor']))
    return e
