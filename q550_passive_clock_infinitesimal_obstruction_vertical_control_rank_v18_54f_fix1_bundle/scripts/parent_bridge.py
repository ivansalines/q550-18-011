#!/usr/bin/env python3
"""Verified parent e archive bridge, including full nested Q550 dynamics genealogy."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,shutil,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text(encoding='utf8'))

def sha_stream(fd):
    h=hashlib.sha256()
    for block in iter(lambda: fd.read(1024*1024),b''):
        h.update(block)
    return h.hexdigest()

def load_parent_e(stack):
    parent=ROOT/'inputs'/CFG['parent_e_filename']
    if not parent.is_file():raise RuntimeError('AUTHENTIC_PARENT_E_MISSING')
    with parent.open('rb') as f: actual=sha_stream(f)
    if actual!=CFG['parent_e_sha256']:
        raise RuntimeError('AUTHENTIC_PARENT_E_SHA256_FAILURE')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_1854f_e_')))
    with zipfile.ZipFile(parent) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('AUTHENTIC_PARENT_E_CRC_FAILURE '+bad)
        roots={name.split('/')[0] for name in z.namelist() if '/' in name}
        if len(roots)!=1:raise RuntimeError('PARENT_E_ZIP_ROOT_INCONSISTENT')
        pref=next(iter(roots))+'/'
        sizes={}
        for manifest_name in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            m=json.loads(z.read(pref+manifest_name))['files']
            for rel,expected in m.items():
                with z.open(pref+rel) as inp:sha=sha_stream(inp)
                if expected!=sha:raise RuntimeError('PARENT_E_MANIFEST_BREACH '+rel)
            sizes[manifest_name]=len(m)
        if sizes!={'SOURCE_MANIFEST.json':16,'OUTPUT_MANIFEST.json':14}:
            raise RuntimeError('PARENT_E_MANIFEST_UNEXPECTED_COUNTS')
        rep=json.loads(z.read(pref+'results/report.json'))
        if not (rep.get('n_initial_plane_rows')==4536 and
                rep.get('n_physical_local_nodes')==108 and
                rep.get('n_finite_jacobi_ivps')==168 and
                rep.get('max_jacobi_endpoint_xi',100)<=25.6):
            raise RuntimeError('PARENT_E_PHYSICAL_REPORT_INCOMPLETE')
        needed=('inputs_config.json','scripts/parent_io.py','scripts/window_geometry.py',
                'inputs/v18_54d_authenticated_server_sendback.zip',
                'results/physical_window_jacobi_matrices.npz',
                'results/physical_window_local_metrics.csv',
                'results/physical_window_model_trace.csv')
        for rel in needed:
            out=temp/rel;out.parent.mkdir(parents=True,exist_ok=True)
            with z.open(pref+rel) as inp,out.open('wb') as fout:
                shutil.copyfileobj(inp,fout,1024*1024)
    sys.path.insert(0,str(temp/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_1854f_epio',temp/'scripts/parent_io.py')
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    d,zmod,torq,tangent,traces,bgeom,vgeom,pmat,dmat,finite,local,trace,ancestor=mod.load_d_parent(stack)
    with np.load(temp/'results/physical_window_jacobi_matrices.npz',allow_pickle=False) as dat:
        emat={k:np.array(dat[k]) for k in dat.files}
    with (temp/'results/physical_window_model_trace.csv').open(newline='') as f:
        trace_rows=list(csv.DictReader(f))
    with (temp/'results/physical_window_local_metrics.csv').open(newline='') as f:
        metric_rows=list(csv.DictReader(f))
    if len(trace_rows)!=108 or len(metric_rows)!=648 or len(traces)!=6:
        raise RuntimeError('PARENT_E_ROW_COUNT_MISMATCH')
    for tag in sorted(traces):
        if emat[tag+'__finite_phi_11d'].shape!=(28,11,11) or \
            emat[tag+'__finite_xi_h_nfev'].shape!=(28,3) or \
            emat[tag+'__physical_local_times'].shape!=(18,):
            raise RuntimeError('PARENT_E_JACOBI_MATRIX_SHAPE_MISMATCH '+tag)
    print('AUTHENTIC_V1854E_PARENT_PASS',sizes,'FULL_GENEALOGY',len(ancestor),flush=True)
    return dict(d=d,zmod=zmod,torque=torq,tangent=tangent,traces=traces,
                bgeom=bgeom,vgeom=vgeom,e_matrices=emat,e_trace=trace_rows,
                e_metric=metric_rows,e_report=rep,ancestor=dict(parent_e=sizes,**ancestor))
