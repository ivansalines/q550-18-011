#!/usr/bin/env python3
"""Authenticated v18.54d full-replay gateway, including original Q550 genealogy."""
from __future__ import annotations
from contextlib import ExitStack
from pathlib import Path
import sys,io,json,zipfile,hashlib,shutil,tempfile,importlib.util,csv
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())

def sha_stream(f):
    h=hashlib.sha256()
    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def load_d_parent(stack:ExitStack):
    p=ROOT/'inputs'/CFG['parent_d_filename']
    if not p.is_file():raise RuntimeError('AUTHENTIC_V1854D_PARENT_NOT_FOUND')
    with p.open('rb') as f:actual=sha_stream(f)
    if actual!=CFG['parent_d_sha256']:raise RuntimeError('AUTHENTIC_V1854D_PARENT_SHA256_MISMATCH')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_v1854e_parentd_')))
    with zipfile.ZipFile(p,'r') as archive:
        bad=archive.testzip()
        if bad:raise RuntimeError('PARENT_D_ZIP_CRC_FAIL '+bad)
        roots={s.split('/')[0] for s in archive.namelist() if '/' in s}
        if len(roots)!=1:raise RuntimeError('PARENT_D_ROOT_NOT_UNIQUE')
        pref=next(iter(roots))+'/'
        counts={}
        for m in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            manifest=json.loads(archive.read(pref+m))['files']
            for rel,expected in manifest.items():
                with archive.open(pref+rel) as reader:obtained=sha_stream(reader)
                if obtained!=expected:raise RuntimeError('PARENT_D_MANIFEST_BREACH '+rel)
            counts[m]=len(manifest)
        report=json.loads(archive.read(pref+'results/report.json'))
        if report.get('n_local_rows')!=2196 or report.get('n_finite_rows')!=1872 or report.get('n_cases')!=6:
            raise RuntimeError('PARENT_D_INCOMPLETE_REPORT')
        rels=['inputs_config.json','scripts/run_audit.py','scripts/flow_geometry.py',
              'inputs/v18_54c_authenticated_server_sendback.zip',
              'results/flow_horizontal_matrices_11d.npz',
              'results/flow_local_horizontal_defects.csv',
              'results/flow_finite_horizon_jacobi_defects.csv',
              'results/flow_model_trace_consistency.csv']
        for rel in rels:
            target=temp/rel;target.parent.mkdir(parents=True,exist_ok=True)
            with archive.open(pref+rel) as src,target.open('wb') as dst:
                shutil.copyfileobj(src,dst,1024*1024)
    sys.path.insert(0,str(temp/'scripts'))
    name='q550_v1854e_parent_d_run_audit'
    spec=importlib.util.spec_from_file_location(name,temp/'scripts/run_audit.py')
    d=importlib.util.module_from_spec(spec);sys.modules[name]=d;spec.loader.exec_module(d)
    zmod,torq,tangent,traces,bgeom,vgeom,pmat,ancestry=d.stage_parent(stack)
    if len(traces)!=6:raise RuntimeError('PARENT_D_TRACE_COUNT_NOT_SIX')
    with np.load(temp/'results/flow_horizontal_matrices_11d.npz',allow_pickle=False) as m:
        dmat={k:np.array(m[k]) for k in m.files}
    with (temp/'results/flow_finite_horizon_jacobi_defects.csv').open(newline='') as f:
        finite=list(csv.DictReader(f))
    with (temp/'results/flow_local_horizontal_defects.csv').open(newline='') as f:
        local=list(csv.DictReader(f))
    with (temp/'results/flow_model_trace_consistency.csv').open(newline='') as f:
        trace=list(csv.DictReader(f))
    if len(finite)!=1872 or len(local)!=2196 or len(trace)!=366:
        raise RuntimeError('PARENT_D_NUMERIC_TABLE_COUNT_BREACH')
    for tag in sorted(traces):
        if dmat[tag+'__local_Ctrace'].shape!=(61,6,11,5):
            raise RuntimeError('PARENT_D_LOCAL_CTRACE_SHAPE_BREACH '+tag)
        if dmat[tag+'__finite_delta'].shape!=(312,11,5):
            raise RuntimeError('PARENT_D_FINITE_DELTA_SHAPE_BREACH '+tag)
    print('AUTHENTIC_V1854D_REPLAY_PASS',counts,'ANCESTORS',len(ancestry),flush=True)
    return d,zmod,torq,tangent,traces,bgeom,vgeom,pmat,dmat,finite,local,trace,dict(parent_d=counts,**ancestry)
