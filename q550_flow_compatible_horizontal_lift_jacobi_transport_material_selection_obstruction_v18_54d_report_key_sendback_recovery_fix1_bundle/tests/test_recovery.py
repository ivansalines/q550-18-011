#!/usr/bin/env python3
"""Synthetic standalone verification; no Q550 physical data or solvers used."""
import csv, os, sys, tempfile, json, subprocess, shutil, zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from recover_existing_results import recover,COUNTS,NUMERIC,TAGS,LIFTS

def write(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def build(root):
    out=root/'results';out.mkdir(parents=True)
    local=[];finite=[];summary=[];numeric=[];cov=[]
    for i,tag in enumerate(TAGS):
        times=np.linspace(13,54,61)
        hs=(.00875,.0175,.035,.07)
        fs=np.linspace(14,53,13)
        for ti,t in enumerate(times):
            numeric.append(dict(case=tag,xi=t,trace_model_tangent_residual=1.84e-8,trace_model_tangent_residual_relative=1e-8,reconstructed_phase_rate=1.))
            for j,lift in enumerate(LIFTS):
                local.append(dict(case=tag,xi=t,lift=lift,C_model_fro=48.5+j/10,
                    C_trace_conditioned_fro=48.4+j/10,C_model_trace_difference=1e-8,
                    C_phase_obstruction=.02,C_velocity_obstruction=1.,
                    trace_model_dynamics_residual=1.84e-8,
                    right_inverse_error=1e-15,vertical_projection_error=1e-15))
        for j,lift in enumerate(LIFTS):
            summary.append(dict(case=tag,lift=lift,n_local=61,n_finite=52,mean_C_model=48.5+j/10,
               mean_C_trace=48.,max_C_phase=.02,mean_flow_vertical_small_h=.002,
               mean_delta_over_h_mismatch_small=.001,max_flow_phase_small_h=.01,
               max_q_condition=2.,min_vertical_small_h=.001))
        for t in fs:
            for h in hs:
                for j,lift in enumerate(LIFTS):
                    finite.append(dict(case=tag,xi=t,h=h,lift=lift,jacobi_vertical_fro=.1,
                        jacobi_vertical_normalized=.1+j/100, jacobi_div_h_vs_local_trace=.2,
                        jacobi_div_h_vs_model_local=.2,local_trace_fro=.3,
                        flow_induced_phase_constraint_defect=.001,flow_lift_selected_distance=.2,
                        phase_vertical_defect=.0,velocity_vertical_defect=.2,
                        projected_q_condition=2.,proj_configuration_defect=1e-15,
                        projected_lift_identity_defect=1e-15,jacobi_nfev=40,jacobi_steps=5,
                        frozen_midpoint_map_difference=1e-4))
        for k,t in enumerate(fs[:8]):
            cov.append(dict(case=tag,xi=t,h=.07,covariance_defect=1e-15))
    data={
        'flow_local_horizontal_defects.csv':local,
        'flow_finite_horizon_jacobi_defects.csv':finite,
        'flow_case_lift_summary.csv':summary,
        'flow_model_trace_consistency.csv':numeric,
        'flow_passive_covariance.csv':cov,
    }
    for name,rows in data.items():
        assert len(rows)==COUNTS[name],(name,len(rows),COUNTS[name])
        write(out/name,rows)
    arrays={}
    for tag in TAGS:
        arrays[tag+'__local_times']=np.linspace(13,54,61)
        arrays[tag+'__local_Ctrace']=np.zeros((61,6,11,5))
        arrays[tag+'__lift_order']=np.array(LIFTS)
        arrays[tag+'__finite_times']=np.linspace(14,53,13)
        arrays[tag+'__finite_delta']=np.zeros((312,11,5))
    np.savez_compressed(out/'flow_horizontal_matrices_11d.npz',**arrays)

with tempfile.TemporaryDirectory(prefix='v1854d_synthetic_fix1_') as temp:
    root=Path(temp)/'q550_flow_compatible_horizontal_lift_jacobi_transport_material_selection_obstruction_v18_54d_bundle'
    (root/'scripts').mkdir(parents=True)
    src=Path(__file__).resolve().parent/'fixtures'
    for name in ('package_sendback.py','plot_summary.py'):
        shutil.copyfile(src/name,root/'scripts'/name)
    build(root)
    report=recover(root,{'synthetic_parent':'TEST_ONLY'})
    assert report['max_trace_model_dynamics_residual']==1.84e-8
    assert report['parent_54c_replay_max_spin_error'] is None
    assert report['n_jacobi_linear_ivps']==312
    p=subprocess.run([sys.executable,str(root/'scripts/package_sendback.py')],capture_output=True,text=True)
    assert p.returncode==0,p.stderr+'\n'+p.stdout
    sendback=root.parent/(root.name+'_server_sendback.zip')
    with zipfile.ZipFile(sendback) as z:
        assert z.testzip() is None
        m=json.loads(z.read(root.name+'/OUTPUT_MANIFEST.json'))
        assert len(m['files'])==15,len(m['files'])
    assert len(list((root/'results').glob('*.png')))==7
    # A corrupted source CSV must be rejected rather than repackaged.
    num=root/'results'/'flow_model_trace_consistency.csv'
    s=num.read_text().replace('trace_model_tangent_residual','garbled_name',1)
    num.write_text(s)
    try:recover(root,{'synthetic_parent':'TEST_ONLY'},write=False)
    except RuntimeError as e:assert 'MISSING_COLUMN' in str(e)
    else:raise AssertionError('bad report input was accepted')
print('V1854D_FIX1_SYNTHETIC_COMPLETE_RECOVERY_AND_PACKAGING_PASS')
