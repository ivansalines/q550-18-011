#!/usr/bin/env python3
"""Strict numeric cardinalities and ZIP checksum tests, no cwd assumptions."""
from __future__ import annotations
import csv,hashlib,json,zipfile
from pathlib import Path
import numpy as np
from verify_manifest import ROOT,sha,verify
FILES=('physical_window_clock_rephasing_nodes.csv',
       'physical_window_clock_rephasing_case_summary.csv',
       'physical_window_rephasing_baseline_replay.csv',
       'physical_window_rephasing_finite_jacobi.csv',
       'physical_window_rephasing_matrices.npz',
       'report.json','SCIENTIFIC_REPORT_SERVER.md',
       'clock_rephasing_vertical_control.png',
       'clock_rephasing_correction_singularity.png',
       'clock_rephasing_finite_jacobi.png')
COUNTS={'physical_window_clock_rephasing_nodes.csv':1620,
        'physical_window_clock_rephasing_case_summary.csv':90,
        'physical_window_rephasing_baseline_replay.csv':108,
        'physical_window_rephasing_finite_jacobi.csv':840}
REQUIRED={'n_cases':6,'n_physical_local_nodes':108,'n_rephasing_rows':1620,
          'n_case_summary_rows':90,'n_finite_rephasing_rows':840,
          'n_reused_jacobi_maps':168,'n_new_jacobi_ivps':0,'n_new_nonlinear_ivps':0,
          'n_strict_passive_tests':324,'n_state_mixed_counterfactual_tests':1296}

def check_outputs(root=ROOT):
    out=root/'results'
    for name in FILES:
        if not (out/name).is_file() or not (out/name).stat().st_size:
            raise RuntimeError('RESULT_MISSING '+name)
    for name,size in COUNTS.items():
        with (out/name).open(newline='') as fd: rows=list(csv.DictReader(fd))
        if len(rows)!=size:raise RuntimeError('RESULT_CARDINALITY '+name)
        if any(r.get('domain')!='physical_window_only' for r in rows):
            raise RuntimeError('FORMAL_DATA_IN_RESULTS '+name)
    report=json.loads((out/'report.json').read_text())
    for k,v in REQUIRED.items():
        if report.get(k)!=v:raise RuntimeError('REPORT_FIELD '+k)
    if not (report['strict_passive_rank_zero_all'] and report['state_mixed_rank_one_all']):
        raise RuntimeError('CLOCK_RANK_CLASSIFICATION_FAILED')
    if report['physical_window_end']>25.6+1e-10:raise RuntimeError('PHYSICAL_BOUNDARY_CROSSED')
    with np.load(out/'physical_window_rephasing_matrices.npz',allow_pickle=False) as z:
        tags=sorted(k[:-len('__physical_xi')] for k in z.files if k.endswith('__physical_xi'))
        if len(tags)!=6:raise RuntimeError('MATRIX_CASES_WRONG')
        for tag in tags:
            for suffix,shape in [('__physical_xi',(18,)),('__clock_original_source_rows',(18,5)),
                                 ('__DVN_singular_values',(18,5))]:
                if z[tag+suffix].shape!=shape:raise RuntimeError('MATRIX_SHAPE_WRONG '+tag+suffix)
    return {str(Path('results')/name):sha(out/name) for name in FILES}

def zip_sendback(root,dest):
    sources=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
    outputs=json.loads((root/'OUTPUT_MANIFEST.json').read_text())['files']
    rels=sorted(set(sources)|set(outputs)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'})
    with zipfile.ZipFile(dest,'w',allowZip64=True) as z:
        for rel in rels:
            if not (root/rel).is_file():raise RuntimeError('MISSING_ARCHIVE_ENTRY '+rel)
            method=zipfile.ZIP_STORED if rel.endswith(('.zip','.npz','.png')) else zipfile.ZIP_DEFLATED
            z.write(root/rel,root.name+'/'+rel,compress_type=method,compresslevel=6)
    with zipfile.ZipFile(dest) as z:
        if z.testzip():raise RuntimeError('SENDBACK_CRC_FAILED')
        if set(z.namelist())!={root.name+'/'+x for x in rels}:
            raise RuntimeError('SENDBACK_ROOT_MISMATCH')
        for rel,expected in outputs.items():
            if hashlib.sha256(z.read(root.name+'/'+rel)).hexdigest()!=expected:
                raise RuntimeError('SENDBACK_RESULT_HASH_INVALID '+rel)
    return len(outputs)

def package(root=ROOT):
    n=verify(root);outputs=check_outputs(root)
    (root/'OUTPUT_MANIFEST.json').write_text(json.dumps(dict(schema='SHA256-relative-files-v1',files=outputs),indent=2,sort_keys=True)+'\n')
    verify(root,'OUTPUT_MANIFEST.json')
    dest=root.parent/(root.name+'_server_sendback.zip')
    k=zip_sendback(root,dest)
    print('V1854G_SENDBACK_PACKAGE_PASS',n,'sources',k,'outputs',flush=True)
    return dest
if __name__=='__main__':package()
