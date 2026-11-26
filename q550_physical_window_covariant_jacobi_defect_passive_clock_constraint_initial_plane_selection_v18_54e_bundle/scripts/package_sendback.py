#!/usr/bin/env python3
"""Persist full run with SHA-256 and inspect every generated result before export."""
from pathlib import Path
import csv,json,hashlib,zipfile
import numpy as np
root=Path(__file__).resolve().parents[1];out=root/'results'
cfg=json.loads((root/'inputs_config.json').read_text())
files=['report.json','SCIENTIFIC_REPORT_SERVER.md','physical_window_local_metrics.csv',
'physical_window_model_trace.csv','physical_window_jacobi_candidates.csv',
'physical_window_pareto_frontier.csv','physical_window_metric_sensitivity.csv',
'physical_window_initial_plane_summary.csv','physical_window_covariance.csv',
'physical_window_parent_d_replay.csv','physical_window_jacobi_matrices.npz',
'physical_window_local_covariant_norms.png','physical_window_initial_plane_pareto.png',
'physical_window_metric_sensitivity.png']
for name in files:
    if not (out/name).is_file() or (out/name).stat().st_size==0:
        raise RuntimeError('RESULT_MISSING_OR_EMPTY '+name)
report=json.loads((out/'report.json').read_text())
if report['n_cases']!=6 or report['n_finite_jacobi_ivps']!=168 or report['n_initial_plane_rows']!=4536:
    raise RuntimeError('RESULT_CARDINALITY_REPORT_INCOMPLETE')
checks={
    'physical_window_jacobi_candidates.csv':4536,
    'physical_window_metric_sensitivity.csv':840,
    'physical_window_initial_plane_summary.csv':162,
    'physical_window_covariance.csv':168,
    'physical_window_parent_d_replay.csv':24,
    'physical_window_local_metrics.csv':report['n_local_metric_rows'],
    'physical_window_model_trace.csv':report['n_physical_local_nodes'],
    'physical_window_pareto_frontier.csv':report['n_frontier_rows']}
for name,expected in checks.items():
    with (out/name).open(newline='',encoding='utf8') as f:observed=sum(1 for _ in csv.DictReader(f))
    if observed!=expected:raise RuntimeError('RESULT_ROW_COUNT_BREACH '+name+':'+str(observed))
with np.load(out/'physical_window_jacobi_matrices.npz',allow_pickle=False) as arr:
    if len(arr.files)!=24:raise RuntimeError('FINITE_JACOBI_MATRIX_KEY_COUNT_BREACH')
    for case in report['best_by_case']:
        if arr[case+'__finite_phi_11d'].shape!=(28,11,11):raise RuntimeError('PROPAGATOR_MATRIX_BREACH '+case)
        ts=arr[case+'__finite_xi_h_nfev']
        if ts.shape!=(28,3) or np.any(ts[:,0]+ts[:,1]>25.6+1e-10):
            raise RuntimeError('PHYSICAL_BOUNDARY_VIOLATION '+case)
manifest={}
for name in files:
    with (out/name).open('rb') as f:manifest['results/'+name]=hashlib.file_digest(f,'sha256').hexdigest()
(root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':manifest},indent=2)+'\n')
package=root.parent/(root.name+'_server_sendback.zip')
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as zipout:
    for file in sorted(root.rglob('*')):
        if file.is_file() and '.pyc' not in file.suffix and '__pycache__' not in file.parts:
            zipout.write(file,str(Path(root.name)/file.relative_to(root)))
with zipfile.ZipFile(package) as archive:
    bad=archive.testzip()
    if bad:raise RuntimeError('SENDBACK_CRC_FAIL '+bad)
    prefix=root.name+'/'
    for rel,expected in manifest.items():
        if hashlib.sha256(archive.read(prefix+rel)).hexdigest()!=expected:
            raise RuntimeError('PACKAGED_OUTPUT_SHA_BREACH '+rel)
print('V1854E_SENDBACK_PACKAGE_PASS',len(files),'outputs',package,flush=True)
