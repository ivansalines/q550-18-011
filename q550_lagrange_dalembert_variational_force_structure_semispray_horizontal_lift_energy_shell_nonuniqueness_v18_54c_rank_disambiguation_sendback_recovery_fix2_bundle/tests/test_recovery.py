#!/usr/bin/env python3
import importlib.util,sys,json,tempfile,csv
from pathlib import Path
import numpy as np
f=Path(__file__).resolve().parents[1]/'scripts/recover_existing_results.py'
spec=importlib.util.spec_from_file_location('v1854c_recovery',f)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Test JSON number conversion, required to fix the crash.
assert json.dumps({'rank':int(np.int64(5))})=='{"rank": 5}'
# Missing physical results must stop recovery (fail closed).
with tempfile.TemporaryDirectory() as t:
 try:m.check_saved_data(Path(t))
 except RuntimeError as e:assert 'MISSING_RECORDED_RESULT' in str(e)
 else:raise AssertionError('Missing data not rejected')
# Verify report field types and exact counts using synthetic but complete rows.
tags=[f'case_{i}' for i in range(6)]
points=[];lifts=[];cases=[]
for tag in tags:
 cases.append(dict(case=tag,max_accel_replay_error='1e-12',max_velocity_jacobian_error='2e-12',max_energy_balance_error='3e-12',max_parent_generator_error='4e-12',mean_abs_nonpotential_curl='0.02',min_sasaki_rank='11'))
 for i in range(61):
  points.append(dict(case=tag,phase_space_sasaki_rank='11',symplectic_vertical_isotropy='0',force_curl_error='1e-12',lagrange_dalembert_force_defect='2e-12',passive_frame_covariance_defect='3e-12'))
  for l in m.LABELS:lifts.append(dict(case=tag,lift=l,b0_fro='0.1'))
r=m.report_from_csv(points,lifts,cases,{'parent_b':{'SOURCE_MANIFEST.json':16}})
assert r['canonical_symplectic_vertical_orthogonal_rank']==5 and isinstance(r['canonical_symplectic_vertical_orthogonal_rank'],int)
assert r['phase_space_sasaki_metric_rank']==11
for row in points: row['phase_space_sasaki_rank']='5'
try: m.report_from_csv(points,lifts,cases,{'parent_b':{}})
except RuntimeError as e: assert 'PHASE_SPACE_SASAKI_RANK_MISMATCH' in str(e)
else: raise AssertionError('False 5D Sasaki metric rank was accepted')
assert r['n_nodes']==366 and r['n_lift_rows']==2196 and len(json.dumps(r,allow_nan=False))>100
assert 'Six authenticated trajectories' in m.report_md(r)
print('SYNTHETIC_DISTINCT_SASAKI11_SYMPLECTIC5_FAIL_CLOSED_PASS')
