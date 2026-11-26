#!/usr/bin/env python3
"""Strict output-cardinality validation and correct-root final archive packaging."""
from __future__ import annotations
import csv,hashlib,json,sys,zipfile
from pathlib import Path
import numpy as np
from verify_manifest import verify,sha
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'
FILES=('physical_window_vertical_control_rank.csv',
       'physical_window_six_lift_clock_invariance.csv',
       'physical_window_finite_clock_jacobi.csv',
       'physical_window_control_case_summary.csv',
       'physical_window_clock_control_matrices.npz',
       'report.json','SCIENTIFIC_REPORT_SERVER.md',
       'clock_source_physical_window.png',
       'clock_source_finite_first_order_convergence.png')
COUNTS={'physical_window_vertical_control_rank.csv':108,
        'physical_window_six_lift_clock_invariance.csv':648,
        'physical_window_finite_clock_jacobi.csv':1176,
        'physical_window_control_case_summary.csv':6}

def check_outputs(root=ROOT):
    out=root/'results'
    for name in FILES:
        if not (out/name).is_file() or (out/name).stat().st_size==0:
            raise RuntimeError('OUTPUT_MISSING '+name)
    for name,expected in COUNTS.items():
        with (out/name).open(newline='') as f:
            data=list(csv.DictReader(f))
        if len(data)!=expected:raise RuntimeError('OUTPUT_COUNT_WRONG '+name)
    report=json.loads((out/'report.json').read_text())
    required=dict(n_cases=6,n_physical_local_nodes=108,n_historical_lift_checks=648,
                  n_finite_clock_lift_checks=1176,n_reused_jacobi_maps=168,
                  n_new_jacobi_ivps=0,n_new_nonlinear_ivps=0,
                  state_dimension=11,constraint_rank=6,vertical_kernel_dimension=5)
    for k,v in required.items():
        if report.get(k)!=v:raise RuntimeError('REPORT_COUNT_OR_RANK_WRONG '+k)
    with np.load(out/'physical_window_clock_control_matrices.npz',allow_pickle=False) as m:
        cases=sorted(k[:-len('__local_xi')] for k in m.files if k.endswith('__local_xi'))
        if len(cases)!=6:raise RuntimeError('OUTPUT_MATRIX_CASES_NOT_SIX')
        for tag in cases:
            for suffix,shape in [('__local_xi',(18,)),('__clock_source_rows',(18,5)),
                                 ('__clock_control_rows',(18,5)),('__clock_row_coefficients',(18,6))]:
                if m[tag+suffix].shape!=shape:
                    raise RuntimeError('OUTPUT_MATRIX_SHAPE '+tag+suffix)
    return {str(Path('results')/name):sha(out/name) for name in FILES}

def zip_sendback(root,dest):
    records=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
    outs=json.loads((root/'OUTPUT_MANIFEST.json').read_text())['files']
    rels=sorted(set(records)|set(outs)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'})
    if any(not (root/x).is_file() for x in rels):
        raise RuntimeError('ZIP_MISSING_LISTED_FILE')
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for rel in rels:
            method=zipfile.ZIP_STORED if rel.endswith(('.zip','.npz','.png')) else zipfile.ZIP_DEFLATED
            z.write(root/rel,arcname=root.name+'/'+rel,compress_type=method)
    with zipfile.ZipFile(dest) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('FINAL_SENDBACK_CRC_FAILED '+bad)
        root_prefix=root.name+'/'
        if set(z.namelist()) != {root_prefix+r for r in rels}:
            raise RuntimeError('FINAL_SENDBACK_ROOT_OR_PATH_MISMATCH')
        # Check each listed output against archived bytes.
        for rel,expected in outs.items():
            if hashlib.sha256(z.read(root_prefix+rel)).hexdigest()!=expected:
                raise RuntimeError('FINAL_SENDBACK_OUTPUT_HASH_MISMATCH '+rel)
    return len(outs)

def package(root=ROOT):
    nsrc=verify(root,'SOURCE_MANIFEST.json')
    outputs=check_outputs(root)
    (root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'schema':'SHA256-relative-files-v1','files':outputs},indent=2,sort_keys=True)+'\n')
    if verify(root,'OUTPUT_MANIFEST.json')!=len(FILES):
        raise RuntimeError('OUTPUT_MANIFEST_INTERNAL_MISMATCH')
    dest=root.parent/(root.name+'_server_sendback.zip')
    nout=zip_sendback(root,dest)
    print('V1854F_SENDBACK_PACKAGE_PASS',nsrc,'sources',nout,'results',dest,flush=True)
    return dest
if __name__=='__main__':package(ROOT)
