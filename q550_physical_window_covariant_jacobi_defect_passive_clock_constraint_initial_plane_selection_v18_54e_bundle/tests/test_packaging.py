#!/usr/bin/env python3
"""Guard against JSON int64, missing output paths and accidental formal domain."""
import json,sys,tempfile,csv,zipfile,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from run_audit import native_json
r={'int':np.int64(11),'float':np.float64(1.25),'arr':np.array([1,2],np.int64)}
assert json.loads(json.dumps(native_json(r)))=={'int':11,'float':1.25,'arr':[1,2]}
try:
    native_json({'nan':float('nan')})
except ValueError:pass
else:raise RuntimeError('NONFINITE_JSON_ACCEPTED')
assert (root/'scripts/run_audit.py').is_file()
assert (root/'scripts/parent_io.py').is_file()
assert (root/'scripts/package_sendback.py').is_file()
assert (root/'scripts/run_on_server.sh').is_file()
assert (root/'inputs'/json.loads((root/'inputs_config.json').read_text())['parent_d_filename']).is_file()
assert 'scripts/package_sendback.py' in (root/'scripts/run_on_server.sh').read_text()
print('SYNTHETIC_JSON_PATH_PACKAGING_PASS',flush=True)

# Execute the actual sendback packager on a synthetic *full-sized* result set.
# No archived Q550 numbers are invented or replaced, and no Jacobi IVP runs.
import subprocess,shutil
with tempfile.TemporaryDirectory(prefix='q550_v1854e_mockpack_') as scratch:
    fake=Path(scratch)/'q550_v1854e_synthetic_packaging_fixture'
    (fake/'scripts').mkdir(parents=True);(fake/'results').mkdir()
    shutil.copy2(root/'scripts/package_sendback.py',fake/'scripts/package_sendback.py')
    (fake/'inputs_config.json').write_text('{"version":"SYNTHETIC_ONLY"}')
    out=fake/'results'
    cases=['autonomous__autonomous','autonomous__original','autonomous__shared',
           'original__autonomous','original__original','original__shared']
    names={
    'physical_window_jacobi_candidates.csv':4536,
    'physical_window_metric_sensitivity.csv':840,
    'physical_window_initial_plane_summary.csv':162,
    'physical_window_covariance.csv':168,
    'physical_window_parent_d_replay.csv':24,
    'physical_window_local_metrics.csv':648,
    'physical_window_model_trace.csv':108,
    'physical_window_pareto_frontier.csv':168,
    }
    for name,count in names.items():
        with (out/name).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['case','synthetic_marker'])
            for j in range(count):w.writerow([cases[j%6],'MOCK_NOT_PHYSICAL'])
    source={}
    for c in cases:
        source[c+'__finite_xi_h_nfev']=np.tile([13.051,.07,50.],(28,1))
        source[c+'__finite_phi_11d']=np.repeat(np.eye(11)[None,:,:],28,axis=0)
        source[c+'__physical_local_times']=np.linspace(13.05,25.13,18)
        source[c+'__physical_local_Ctrace_11d']=np.zeros((18,6,11,5))
    np.savez_compressed(out/'physical_window_jacobi_matrices.npz',**source)
    (out/'report.json').write_text(json.dumps({'n_cases':6,'n_finite_jacobi_ivps':168,
        'n_initial_plane_rows':4536,'n_local_metric_rows':648,'n_physical_local_nodes':108,
        'n_frontier_rows':168,'best_by_case':{c:{} for c in cases}}))
    (out/'SCIENTIFIC_REPORT_SERVER.md').write_text('SYNTHETIC ONLY, no physical results.\n')
    png=b'\x89PNG\r\n\x1a\n'+b'FAKE_TEST_ONLY'
    for name in ('physical_window_local_covariant_norms.png',
                 'physical_window_initial_plane_pareto.png',
                 'physical_window_metric_sensitivity.png'):
        (out/name).write_bytes(png)
    result=subprocess.run([sys.executable,str(fake/'scripts/package_sendback.py')],
        capture_output=True,text=True,timeout=30)
    if result.returncode!=0:
        raise RuntimeError('SYNTHETIC_COMPLETE_PACKAGE_FAILURE '+result.stdout+result.stderr)
    archive=Path(scratch)/(fake.name+'_server_sendback.zip')
    assert archive.is_file()
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        files=json.loads(z.read(fake.name+'/OUTPUT_MANIFEST.json'))['files']
        assert len(files)==14
print('SYNTHETIC_FULL_SIZE_REPORT_CSV_NPZ_SENDBACK_PASS',flush=True)
