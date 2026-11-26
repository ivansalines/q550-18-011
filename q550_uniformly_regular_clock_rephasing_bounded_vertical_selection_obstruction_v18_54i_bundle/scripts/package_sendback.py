#!/usr/bin/env python3
"""Package Q550 v18.54i after rigorous output cardinality/CRC/hash checks."""
from __future__ import annotations
from pathlib import Path
import json,hashlib,zipfile,csv
ROOT=Path(__file__).resolve().parents[1]
REQUIRED=['physical_window_uniform_C2_clock_families.csv',
  'physical_window_uniform_C2_bounded_residuals.csv',
  'physical_window_nonuniform_chirp_counterfactual.csv',
  'physical_window_localized_curvature_counterexample.csv',
  'physical_window_independent_nonlinear_clock_fd.csv',
  'physical_window_case_summary.csv',
  'report.json','SCIENTIFIC_REPORT_SERVER.md',
  'uniform_C2_regular_clock_correction_cost.png',
  'uniform_C2_bounded_selection_lower_bounds.png',
  'localized_clock_curvature_counterexample.png']

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def package(root=ROOT,expected=True):
    root=Path(root)
    with (root/'SOURCE_MANIFEST.json').open() as f:source=json.load(f)['files']
    for rel,want in source.items():
        if not (root/rel).is_file() or sha(root/rel)!=want:raise RuntimeError('SOURCE_HASH_INVALID '+rel)
    outfiles={}
    for fn in REQUIRED:
        p=root/'results'/fn
        if not p.is_file():raise RuntimeError('RESULT_MISSING '+fn)
        outfiles['results/'+fn]=sha(p)
    if expected:
        cfg=json.loads((root/'inputs_config.json').read_text())
        with (root/'results/report.json').open() as f:d=json.load(f)
        n=cfg['n_cases']*cfg['n_nodes_per_case']
        required={'n_physical_nodes':n,
         'n_regular_family_rows':n*len(cfg['regular_families'])*len(cfg['epsilons']),
         'n_regular_bounded_cap_rows':n*len(cfg['regular_families'])*len(cfg['epsilons'])*len(cfg['correction_caps']),
         'n_nonuniform_chirp_rows':n*len(cfg['high_frequency_families'])*len(cfg['high_frequency_epsilons']),
         'n_localized_curvature_rows':n*len(cfg['adversarial_bump_widths']),
         'n_independent_fd_rows':cfg['n_cases']*6}
        if any(d.get(k)!=v for k,v in required.items()):raise RuntimeError('REPORT_CARDINALITY_INVALID')
        checks={'physical_window_uniform_C2_clock_families.csv':required['n_regular_family_rows'],
          'physical_window_uniform_C2_bounded_residuals.csv':required['n_regular_bounded_cap_rows'],
          'physical_window_nonuniform_chirp_counterfactual.csv':required['n_nonuniform_chirp_rows'],
          'physical_window_localized_curvature_counterexample.csv':required['n_localized_curvature_rows'],
          'physical_window_independent_nonlinear_clock_fd.csv':required['n_independent_fd_rows']}
        for fn,num in checks.items():
            with (root/'results'/fn).open(newline='') as f:
                if sum(1 for r in csv.DictReader(f))!=num:raise RuntimeError('CSV_CARDINALITY_INVALID '+fn)
    om=root/'OUTPUT_MANIFEST.json'
    om.write_text(json.dumps({'files':outfiles,'source_manifest_sha256':sha(root/'SOURCE_MANIFEST.json')},indent=2)+'\n')
    dest=root.parent/(root.name+'_server_sendback.zip')
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for rel in sorted(set(source)|set(outfiles)|{'SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'}):
            z.write(root/rel,arcname=root.name+'/'+rel)
    with zipfile.ZipFile(dest) as z:
        if z.testzip():raise RuntimeError('SENDBACK_BAD_CRC')
        if len(z.namelist())!=len(source)+len(outfiles)+2:raise RuntimeError('WRONG_SENDBACK_ENTRIES')
    print('V1854I_SENDBACK_PACKAGE_PASS',len(source),'sources',len(outfiles),'results',flush=True)
    print('SENDBACK_PATH',dest,flush=True)
    return dest
if __name__=='__main__':package()
