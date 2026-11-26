#!/usr/bin/env python3
"""Existing-output-only recovery for a v18.54g plot invocation mismatch.

Do not change or re-run the authenticated original audit. Fail closed on any
missing or incomplete output; preserve all numeric CSV/NPZ/report bytes.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, inspect, json, os, sys
from pathlib import Path

ORIGINAL='q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle'
EXPECTED_ROWS={'physical_window_clock_rephasing_nodes.csv':1620,
               'physical_window_clock_rephasing_case_summary.csv':90,
               'physical_window_rephasing_baseline_replay.csv':108,
               'physical_window_rephasing_finite_jacobi.csv':840}
PERSISTED=tuple(EXPECTED_ROWS)+('physical_window_rephasing_matrices.npz','report.json')


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()


def load_module(file,name):
    spec=importlib.util.spec_from_file_location(name,file)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


def read_csv(path):
    with path.open('r',newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def verify_saved(root):
    import numpy as np
    out=root/'results'
    if not (root/'SOURCE_MANIFEST.json').is_file():
        raise RuntimeError('ORIGINAL_SOURCE_MANIFEST_MISSING')
    manifest=json.loads((root/'SOURCE_MANIFEST.json').read_text())['files']
    if len(manifest)!=15:raise RuntimeError('ORIGINAL_MANIFEST_SOURCE_COUNT_BAD')
    for rel,digest in manifest.items():
        if not (root/rel).is_file() or sha(root/rel)!=digest:
            raise RuntimeError('ORIGINAL_SOURCE_HASH_MISMATCH '+rel)
    print('ORIGINAL_SOURCE_MANIFEST_PASS',len(manifest),flush=True)
    if not out.is_dir():raise RuntimeError('ORIGINAL_RESULTS_MISSING')
    missing=[n for n in PERSISTED if not (out/n).is_file() or not (out/n).stat().st_size]
    if missing:raise RuntimeError('PERSISTED_RESULT_MISSING '+', '.join(missing))
    snapshots={n:sha(out/n) for n in PERSISTED}
    tables={name:read_csv(out/name) for name in EXPECTED_ROWS}
    for name,expected in EXPECTED_ROWS.items():
        if len(tables[name])!=expected:raise RuntimeError('RECOVERY_CARDINALITY '+name)
        if any(row.get('domain')!='physical_window_only' for row in tables[name]):
            raise RuntimeError('RECOVERY_FORMAL_WINDOW_LEAK '+name)
    rows=tables['physical_window_clock_rephasing_nodes.csv']
    summary=tables['physical_window_clock_rephasing_case_summary.csv']
    local=tables['physical_window_rephasing_baseline_replay.csv']
    finite=tables['physical_window_rephasing_finite_jacobi.csv']
    cases={r['case'] for r in local}
    if len(cases)!=6:raise RuntimeError('RECOVERY_CASE_COUNT')
    if set(r['case'] for r in rows)!=cases or set(r['case'] for r in finite)!=cases:
        raise RuntimeError('RECOVERY_CASE_KEYS_DIFFER')
    variants={r['variant'] for r in rows}
    if len(variants)!=15:raise RuntimeError('RECOVERY_VARIANT_COUNT')
    if {r['clock_class'] for r in rows}!={'strict_passive','state_mixed_counterfactual'}:
        raise RuntimeError('RECOVERY_CLOCK_CLASSES')
    for case in cases:
        rcase=[r for r in rows if r['case']==case]
        fcase=[r for r in finite if r['case']==case]
        if len(rcase)!=270 or len(fcase)!=140:
            raise RuntimeError('RECOVERY_CASE_CARDINALITY '+case)
        if len({float(r['xi']) for r in rcase})!=18:
            raise RuntimeError('RECOVERY_LOCAL_GRID '+case)
    if any(float(r['xi_end'])>25.6+1e-10 for r in finite):
        raise RuntimeError('RECOVERY_PHYSICAL_WINDOW_EXCEEDED')
    for row in rows:
        k=int(row['rank_clock_vertical']);cls=row['clock_class']
        if cls=='strict_passive' and k!=0:raise RuntimeError('PASSIVE_RANK_NOT_ZERO')
        if cls=='state_mixed_counterfactual' and k!=1:raise RuntimeError('MIXED_RANK_NOT_ONE')
    with np.load(out/'physical_window_rephasing_matrices.npz',allow_pickle=False) as z:
        tags=sorted(k[:-len('__physical_xi')] for k in z.files if k.endswith('__physical_xi'))
        if sorted(tags)!=sorted(cases):raise RuntimeError('RECOVERY_MATRIX_CASES_DIFFER')
        for tag in tags:
            for key,shape in [('__physical_xi',(18,)),('__clock_original_source_rows',(18,5)),('__DVN_singular_values',(18,5))]:
                data=z[tag+key]
                if data.shape!=shape or not np.all(np.isfinite(data)):
                    raise RuntimeError('RECOVERY_MATRIX_INVALID '+tag+key)
    report=json.loads((out/'report.json').read_text(encoding='utf8'))
    req={'n_cases':6,'n_physical_local_nodes':108,'n_rephasing_rows':1620,
         'n_case_summary_rows':90,'n_finite_rephasing_rows':840,
         'n_reused_jacobi_maps':168,'n_new_jacobi_ivps':0,'n_new_nonlinear_ivps':0,
         'n_strict_passive_tests':324,'n_state_mixed_counterfactual_tests':1296}
    for key,value in req.items():
        if report.get(key)!=value:raise RuntimeError('RECOVERY_REPORT_FIELD '+key)
    if not report.get('strict_passive_rank_zero_all') or not report.get('state_mixed_rank_one_all'):
        raise RuntimeError('RECOVERY_RANK_DECISION_INCONSISTENT')
    if float(report['physical_window_end'])>25.6+1e-10:
        raise RuntimeError('RECOVERY_REPORT_FORMAL_WINDOW')
    if len(summary)!=90:raise RuntimeError('RECOVERY_SUMMARIES_BAD')
    print('V1854G_EXISTING_NUMERICS_PASS',len(local),len(rows),len(summary),len(finite),'cases',len(cases),flush=True)
    return (rows,local,finite,report,snapshots)


def regenerate(root,verified=None):
    rows,local,finite,report,before=verified if verified is not None else verify_saved(root)
    out=root/'results';scripts=root/'scripts'
    sys.path.insert(0,str(scripts))
    plotmod=load_module(scripts/'plot_summary.py','v1854g_original_plot_for_recovery')
    plot=plotmod.plot
    signature=inspect.signature(plot)
    params=list(signature.parameters)
    # Both historical and patched plotting routines are supported; no guesswork.
    if len(params)!=4:
        raise RuntimeError('UNEXPECTED_LOCAL_V1854G_PLOT_SIGNATURE '+str(signature))
    plot(rows,local,finite,out)
    print('PLOT_SIGNATURE_VERIFIED','4: rows,local,finite,out',flush=True)
    sci=out/'SCIENTIFIC_REPORT_SERVER.md'
    with sci.open('w',encoding='utf8') as fd:
        fd.write('# Q550 v18.54g — Passive-clock rephasing rigidity and clock-definition sensitivity\n\n')
        fd.write('**'+report['decision']+'**\n\n')
        fd.write('108 physical nodes, 1620 pointwise comparisons, 840 finite comparisons (168 archived Jacobi maps).\n\n')
        fd.write('All strict passive rescalings retain rank 0; all tested state-mixed clocks show rank 1. ')
        fd.write('Original physical-clock covariance error max {:.3e}; redefined-clock covariance error max {:.3e}.\n\n'.format(report['max_original_clock_covariance_error'],report['max_coordinate_covariance_error']))
        fd.write('A configuration-dependent time redefinition changes the physical clock convention and is **not** a material erasure of the original obstruction.\n')
        fd.write('\n_This report was completed from the already archived authentic report.json, not recomputed via new IVPs._\n')
    after={n:sha(out/n) for n in PERSISTED}
    if after!=before:raise RuntimeError('ORIGINAL_NUMERIC_OR_REPORT_CHANGED')
    print('V1854G_NUMERIC_AND_REPORT_HASHES_UNCHANGED',len(after),flush=True)
    pkg=load_module(scripts/'package_sendback.py','v1854g_original_package_for_recovery')
    sendback=pkg.package(root)
    # Verify ZIP metadata and hash of every original scientific output.
    if not sendback.is_file():raise RuntimeError('SENDBACK_NOT_CREATED')
    with __import__('zipfile').ZipFile(sendback) as z:
        if z.testzip() is not None:raise RuntimeError('SENDBACK_CRC_FAILURE')
        for name,digest in after.items():
            member=root.name+'/results/'+name
            if hashlib.sha256(z.read(member)).hexdigest()!=digest:
                raise RuntimeError('SENDBACK_NUMERIC_HASH_NOT_PRESERVED '+name)
    print('V1854G_RECOVERY_COMPLETE_AUTHENTIC',sendback,flush=True)
    return sendback


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,required=True)
    args=parser.parse_args()
    root=args.source.resolve()
    if root.name!=ORIGINAL:raise RuntimeError('ORIGINAL_DIRECTORY_NAME_MISMATCH')
    verified=verify_saved(root)
    regenerate(root,verified)

if __name__=='__main__':main()
