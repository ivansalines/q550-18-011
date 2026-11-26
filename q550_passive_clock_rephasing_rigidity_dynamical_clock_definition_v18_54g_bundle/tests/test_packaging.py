#!/usr/bin/env python3
"""Full ZIP/report/CSV/NPZ mock packaging from an isolated root, with negative test."""
from pathlib import Path
import tempfile,sys,csv,json,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import check_outputs,zip_sendback,COUNTS,FILES,REQUIRED
from verify_manifest import sha

def check():
  with tempfile.TemporaryDirectory(prefix='v1854g_mock_') as t:
    root=Path(t)/'v18_54g_mock_bundle';out=root/'results';out.mkdir(parents=True)
    for name,count in COUNTS.items():
      cols=['domain','case']
      with (out/name).open('w',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=cols);w.writeheader()
        for i in range(count):w.writerow(dict(domain='physical_window_only',case='mock'))
    mats={}
    for i in range(6):
      name='mockcase'+str(i)
      mats[name+'__physical_xi']=np.arange(18,dtype=float)
      mats[name+'__clock_original_source_rows']=np.ones((18,5))
      mats[name+'__DVN_singular_values']=np.ones((18,5))
    np.savez_compressed(out/'physical_window_rephasing_matrices.npz',**mats)
    rep=dict(REQUIRED,strict_passive_rank_zero_all=True,state_mixed_rank_one_all=True,physical_window_end=25.58)
    (out/'report.json').write_text(json.dumps(rep)+'\n')
    for f in FILES:
      if not (out/f).exists():(out/f).write_bytes(b'mock PNG' if f.endswith('.png') else b'mock')
    m=check_outputs(root)
    (root/'readme.txt').write_text('test archive')
    (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':{'readme.txt':sha(root/'readme.txt')}}))
    (root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'files':m}))
    dest=Path(t)/'mock_sendback.zip'
    n=zip_sendback(root,dest)
    assert n==len(FILES)
    with zipfile.ZipFile(dest) as z:
      assert z.testzip() is None
    # Negative check: refuse incorrect data instead of writing a success certificate.
    with (out/'physical_window_rephasing_baseline_replay.csv').open('a') as fd:fd.write('formal_continuation,mock\n')
    try:check_outputs(root)
    except RuntimeError:pass
    else:raise AssertionError('WRONG_COUNT_ACCEPTED')
  print('SYNTHETIC_COMPLETE_RESULT_REPORT_ZIP_PATH_TEST_PASS')
if __name__=='__main__':check()
