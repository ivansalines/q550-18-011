#!/usr/bin/env python3
"""Real package function tested with synthetic full-size rows and coherent paths."""
from pathlib import Path
import sys,csv,json,hashlib,tempfile,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import COUNTS,FILES,check_outputs,zip_sendback

def check():
    with tempfile.TemporaryDirectory(prefix='v1854f_pkg_') as temporary:
        root=Path(temporary)/'q550_test_full_root';out=root/'results';out.mkdir(parents=True)
        for name,n in COUNTS.items():
            with (out/name).open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['case','xi','x']);w.writerows([['synthetic',13.05,float(i)] for i in range(n)])
        r=dict(n_cases=6,n_physical_local_nodes=108,n_historical_lift_checks=648,
               n_finite_clock_lift_checks=1176,n_reused_jacobi_maps=168,
               n_new_jacobi_ivps=0,n_new_nonlinear_ivps=0,
               state_dimension=11,constraint_rank=6,vertical_kernel_dimension=5)
        (out/'report.json').write_text(json.dumps(r))
        (out/'SCIENTIFIC_REPORT_SERVER.md').write_text('SYNTHETIC TEST DATA — NOT SCIENTIFIC RESULTS')
        for name in FILES:
            if name.endswith('.png'):(out/name).write_bytes(b'not a real plot: packaging path test')
        matrices={}
        for i in range(6):
            tag=f'synthetic_{i}'
            matrices[tag+'__local_xi']=np.linspace(13.05,25.6,18)
            matrices[tag+'__clock_source_rows']=np.zeros((18,5))
            matrices[tag+'__clock_control_rows']=np.zeros((18,5))
            matrices[tag+'__clock_row_coefficients']=np.zeros((18,6))
        np.savez(out/'physical_window_clock_control_matrices.npz',**matrices)
        hashes=check_outputs(root)
        (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':{'source_test.txt':hashlib.sha256(b'test').hexdigest()}}))
        (root/'source_test.txt').write_text('test')
        (root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':hashes}))
        dest=Path(temporary)/'test_sendback.zip'
        assert zip_sendback(root,dest)==len(FILES)
        with zipfile.ZipFile(dest) as z:
            assert z.testzip() is None
            assert all(k.startswith(root.name+'/') for k in z.namelist())
        # Missing or incomplete rows must never become an authenticated report.
        with (out/'physical_window_vertical_control_rank.csv').open('a') as f:f.write('synthetic,0,0\n')
        try:check_outputs(root)
        except RuntimeError as exc:assert 'OUTPUT_COUNT_WRONG' in str(exc)
        else:raise AssertionError('SILENTLY_ACCEPTED_EXTRA_DATA')
    print('SYNTHETIC_FULL_SIZE_REPORT_MANIFEST_ZIP_PACKAGING_PASS')
if __name__=='__main__':check()
