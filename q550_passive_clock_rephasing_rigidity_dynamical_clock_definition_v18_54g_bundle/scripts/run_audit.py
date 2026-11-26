#!/usr/bin/env python3
"""Q550 v18.54g — passive rephasing rigidity vs changed clock definition.

Actual Q550 nonlinear/linear IVPs never reintegrated; all sampled nodes from
an authenticated f/e/d archive. Distinguish physical time from coordinate labels.
"""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from clock_rephasing import E,setup,finite_probe
from parent_f import ROOT,CFG,parent
OUT=ROOT/'results'

def write_csv(path,rows):
    if not rows:raise RuntimeError('EMPTY_TABLE '+str(path))
    cols=list(rows[0].keys())
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='raise')
        w.writeheader();w.writerows(rows)

def check_native(o):
    if isinstance(o,np.generic):return check_native(o.item())
    if isinstance(o,np.ndarray):return check_native(o.tolist())
    if isinstance(o,dict):return {str(k):check_native(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)):return [check_native(v) for v in o]
    if isinstance(o,float) and not np.isfinite(o):raise RuntimeError('NONFINITE_REPORT')
    return o

def run(smoke=False,smoke_all=False):
  with ExitStack() as stack:
    p=parent(stack)
    d=p['d'];zmod=p['zmod'];torq=p['torque'];tangent=p['tangent']
    traces=p['traces'];e_m=p['e_matrices'];f_m=p['f_matrices']
    params=zmod.CFG['parameters'];mx=float(params['m_x'])
    cases=sorted(traces) if (smoke_all or not smoke) else ['original__shared']
    rows=[];case_rows=[];local=[];finite=[];matrices={}
    max_cov=0.;max_replay=0.;max_finite_replay=0.;max_constraint=0.;max_trace=0.
    active=0;passive=0;max_can=0.;min_dvn=1e100
    variant_def={q['name']:q for q in CFG['variants']}
    historical=[r for r in p['f_rows']]
    old_by_key={(r['case'],round(float(r['xi']),10)):r for r in historical}
    ffinite_by_key={(r['case'],round(float(r['xi']),10),round(float(r['h']),10)):r
                    for r in p['f_finite'] if r['lift']=='cartesian'}
    for case in cases:
      xi,z,C,g=traces[case]
      z_of=CubicSpline(xi,z,axis=0,extrapolate=False)
      rule=case.split('__')[1];kappa=float(zmod.CFG['kappa_rules'][rule])
      phase,omega,diag=zmod.phase_and_source(case,xi,z,g,torq)
      if diag['max_source_10d_fit_error']>1e-6:raise RuntimeError('PHASE_RECONSTRUCTION_INVALID')
      times=e_m[case+'__physical_local_times']
      if len(times)!=18:raise RuntimeError('PARENT_F_PHYSICAL_GRID')
      select=times[:2] if smoke else times
      samples={};node_rows=[]
      for idx,t in enumerate(select):
        t=float(t)
        if not CFG['physical_xi_start']-CFG['boundary_tol']<=t<=CFG['physical_xi_end']+CFG['boundary_tol']:
          raise RuntimeError('FORMAL_CLOCK_SAMPLE_EXCLUDED')
        zz=np.asarray(z_of(t),float)
        ph=float(phase(t))
        J=tangent.config_jacobian(zz,mx)
        DV=tangent.physical_velocity_jacobian(zz,mx)
        A=tangent.jacobian_11d(zz,ph,omega,kappa,params,torq)
        fmodel=tangent.rhs_material_xi(zz,ph,omega,kappa,params,torq)
        trace_res=float(np.linalg.norm(z_of.derivative()(t)-fmodel))
        max_trace=max(max_trace,trace_res)
        if trace_res>1e-5:raise RuntimeError('TRACE_MODEL_MISMATCH')
        L0=d.lift_at(zz,ph,omega,kappa,params,torq,tangent,p['bgeom'],p['vgeom'],'cartesian')
        H=np.vstack((J,E));us,ss,vh=np.linalg.svd(H,full_matrices=True)
        if ss[-1]<1e-9:raise RuntimeError('CONSTRAINT_RANK_FAILURE')
        N=vh[6:,:].T
        if N.shape!=(11,5):raise RuntimeError('VERTICAL_DIMENSION_INVALID')
        if np.linalg.norm(H@N)+np.linalg.norm(H@L0-np.vstack((np.eye(5),np.zeros((1,5)))))>2e-9:
          raise RuntimeError('BASE_CONSTRAINT_FAILURE')
        ref=old_by_key.get((case,round(t,10)))
        if ref is None:raise RuntimeError('PARENT_F_LOCAL_NODE_NOT_FOUND')
        b0=E@A@L0
        replay=float(abs(np.linalg.norm(b0)-float(ref['clock_source_fro'])))
        max_replay=max(max_replay,replay)
        if replay>CFG['max_ancestor_replay_error']:raise RuntimeError('PARENT_F_CLOCK_REPLAY_BREACH')
        dvn=DV@N
        singular=np.linalg.svd(dvn,compute_uv=False)
        min_dvn=min(min_dvn,float(singular[-1]))
        local.append(dict(case=case,xi=t,parent_f_source_norm=float(np.linalg.norm(b0)),
          parent_f_source_norm_replay_error=replay,
          strict_clock_control=float(np.linalg.norm(E@A@N)),
          min_DVN_singular_value=float(singular[-1]),max_DVN_singular_value=float(singular[0]),
          trace_model_residual=trace_res,domain='physical_window_only'))
        if not smoke:
          matrices.setdefault(case+'__physical_xi',[]).append(t)
          matrices.setdefault(case+'__clock_original_source_rows',[]).append(b0[0])
          matrices.setdefault(case+'__DVN_singular_values',[]).append(singular)
        samples[t]=dict(A=A,J=J,DV=DV,L0=L0,N=N,b0=b0)
        for v in CFG['variants']:
          beta=np.array(v['beta'],float);scale=float(v['scale']);name=v['name']
          value=setup(A,J,DV,L0,beta,scale,N,CFG['absolute_control_tol'],CFG['relative_control_tol'])
          max_cov=max(max_cov,value['max_covariance_defect'])
          max_constraint=max(max_constraint,float(np.linalg.norm(np.vstack((J,value['new_cov']))@value['L']-np.vstack((np.eye(5),np.zeros((1,5)))))))
          if max_cov>CFG['max_covariance_defect'] or max_constraint>CFG['max_constraint_defect']:
            raise RuntimeError('REPHASING_COVARIANCE_OR_CONSTRAINT_FAILURE '+name)
          if v['clock_class']=='strict_passive':
            passive+=1
            if value['rank']!=0 or value['control_norm']>1e-8:
              raise RuntimeError('PASSIVE_REPHASING_RANK_LOST')
            if value['no_rephase_normalized_source_deviation']>1e-8:
              raise RuntimeError('PASSIVE_REPHASING_SOURCE_NOT_NORMALIZED')
          else:
            active+=1
            if value['rank']!=1 or value['minimal_corrected_source']>1e-7:
              raise RuntimeError('COUNTERFACTUAL_CLOCK_CONTROL_NOT_OPEN '+name)
          max_can=max(max_can,value['passive_source_defect'],value['passive_control_defect'])
          rows.append(dict(case=case,xi=t,variant=name,clock_class=v['clock_class'],
            scale=scale,beta_norm=float(np.linalg.norm(beta)),beta_direction=int(np.argmax(abs(beta))+1) if np.linalg.norm(beta) else 0,
            rank_clock_vertical=value['rank'],clock_vertical_control_fro=value['control_norm'],
            clock_source_norm=value['source_norm'],normalized_clock_source_norm=value['source_norm']/scale,
            minimal_corrected_clock_source=value['minimal_corrected_source'],
            min_vertical_correction_norm='' if value['min_correction_norm'] is None else value['min_correction_norm'],
            original_physical_clock_source_error=value['passive_source_defect'],
            original_physical_clock_control_error=value['passive_control_defect'],
            redefined_clock_source_covariance_error=value['redefined_source_defect'],
            redefined_clock_control_covariance_error=value['redefined_control_defect'],
            max_covariance_defect=value['max_covariance_defect'],
            strict_clock_source_normalized_difference=value['no_rephase_normalized_source_deviation'],
            domain='physical_window_only'))
      fin=e_m[case+'__finite_xi_h_nfev'];phi=e_m[case+'__finite_phi_11d']
      for i in range(2 if smoke else len(fin)):
        t,h,nfev=map(float,fin[i]);tend=t+h
        if t<CFG['physical_xi_start']-CFG['boundary_tol'] or tend>CFG['physical_xi_end']+CFG['boundary_tol']:
            raise RuntimeError('FINITE_FORMAL_CLOCK_EXCLUDED')
        z0=np.asarray(z_of(t),float);z1=np.asarray(z_of(tend),float)
        ph=float(phase(t))
        J0=tangent.config_jacobian(z0,mx);J1=tangent.config_jacobian(z1,mx)
        DV=tangent.physical_velocity_jacobian(z0,mx)
        A0=tangent.jacobian_11d(z0,ph,omega,kappa,params,torq)
        L0=d.lift_at(z0,ph,omega,kappa,params,torq,tangent,p['bgeom'],p['vgeom'],'cartesian')
        H=np.vstack((J0,E));N=np.linalg.svd(H,full_matrices=True)[2][6:].T
        for vname in CFG['finite_variants']:
            v=variant_def[vname];beta=np.array(v['beta'],float);scale=float(v['scale'])
            val=setup(A0,J0,DV,L0,beta,scale,N,CFG['absolute_control_tol'],CFG['relative_control_tol'])
            finout=finite_probe(phi[i],J1,val,beta,scale,h)
            if finout['finite_covariance_error']>CFG['max_covariance_defect']:
                raise RuntimeError('FINITE_COVARIANCE_FAILURE')
            if vname=='passive_identity':
                old=ffinite_by_key.get((case,round(t,10),round(h,10)))
                if old is None:raise RuntimeError('PARENT_F_FINITE_MAP_KEY_MISSING')
                discrep=abs(float(old['clock_rate'])-finout['clock_rate'])
                max_finite_replay=max(max_finite_replay,discrep)
                if discrep>CFG['max_ancestor_replay_error']:
                    raise RuntimeError('PARENT_F_FINITE_CLOCK_REPLAY_BREACH')
            finite.append(dict(case=case,xi=t,xi_end=tend,h=h,variant=vname,
                clock_class=v['clock_class'],scale=scale,beta_norm=float(np.linalg.norm(beta)),
                clock_rate=finout['clock_rate'],local_clock_rate=finout['local_clock_rate'],
                finite_to_local_error=finout['finite_to_local_error'],
                finite_coordinate_covariance_error=finout['finite_covariance_error'],
                flow_projected_condition=finout['projected_condition'],
                flow_right_inverse_error=finout['flow_right_inverse_error'],
                new_jacobi_ivps=0,domain='physical_window_only'))
      print('V1854G_CASE',case,'local',len(node_rows) if node_rows else len(select)*len(CFG['variants']),
            'finite',len(fin) * len(CFG['finite_variants']) if not smoke else 2*len(CFG['finite_variants']),
            'source_min',f'{min(float(r["parent_f_source_norm"]) for r in local if r["case"]==case):.6g}',
            flush=True)
    if smoke:
      expected=(12,180,60) if smoke_all else (2,30,10)
      if (len(local),len(rows),len(finite))!=expected:raise RuntimeError('SMOKE_COUNTS_BAD')
      print('AUTHENTIC_V1854G_SMOKE_PASS','nodes',len(local),'rephasing',len(rows),'finite',len(finite),flush=True)
      return
    if (len(local),len(rows),len(finite),len(cases))!=(108,1620,840,6):
        raise RuntimeError('AUDIT_OUTPUT_CARDINALITY_FAILURE')
    grouped=defaultdict(list)
    for r in rows:grouped[(r['case'],r['variant'])].append(r)
    for (case,vname),arr in sorted(grouped.items()):
      if len(arr)!=18:raise RuntimeError('CASE_VARIANT_NOT_18_NODES')
      case_rows.append(dict(case=case,variant=vname,clock_class=arr[0]['clock_class'],
        mean_clock_source=float(np.mean([r['clock_source_norm'] for r in arr])),
        mean_control_norm=float(np.mean([r['clock_vertical_control_fro'] for r in arr])),
        rank_zero_nodes=sum(r['rank_clock_vertical']==0 for r in arr),
        rank_one_nodes=sum(r['rank_clock_vertical']==1 for r in arr),
        max_covariance_defect=max(r['max_covariance_defect'] for r in arr),
        mean_min_correction=float(np.mean([r['min_vertical_correction_norm'] for r in arr])) if arr[0]['clock_class']!='strict_passive' else '',
        domain='physical_window_only'))
    if len(case_rows)!=90:raise RuntimeError('SUMMARY_CARDINALITY')
    OUT.mkdir(exist_ok=True)
    for name,data in [('physical_window_clock_rephasing_nodes.csv',rows),
                      ('physical_window_clock_rephasing_case_summary.csv',case_rows),
                      ('physical_window_rephasing_baseline_replay.csv',local),
                      ('physical_window_rephasing_finite_jacobi.csv',finite)]:write_csv(OUT/name,data)
    for k,v in list(matrices.items()):matrices[k]=np.array(v,float)
    np.savez_compressed(OUT/'physical_window_rephasing_matrices.npz',**matrices)
    decision=('PASSIVE_REPHASING_RANK_ZERO_RIGIDITY__STATE_MIXED_CLOCK_RANK_ONE_COUNTERFACTUAL__'
              'COVARIANT_ORIGINAL_CLOCK_OBSTRUCTION_PRESERVED__NO_UNIQUE_MATERIAL_CLOCK')
    report=dict(version='Q550-v18.54g',decision=decision,n_cases=6,
      n_physical_local_nodes=len(local),n_rephasing_rows=len(rows),n_case_summary_rows=len(case_rows),
      n_finite_rephasing_rows=len(finite),n_reused_jacobi_maps=168,
      n_new_jacobi_ivps=0,n_new_nonlinear_ivps=0,
      n_strict_passive_tests=passive,n_state_mixed_counterfactual_tests=active,
      strict_passive_rank_zero_all=all(r['rank_clock_vertical']==0 for r in rows if r['clock_class']=='strict_passive'),
      state_mixed_rank_one_all=all(r['rank_clock_vertical']==1 for r in rows if r['clock_class']=='state_mixed_counterfactual'),
      max_original_clock_covariance_error=max_can,max_coordinate_covariance_error=max_cov,
      max_parent_f_source_replay_error=max_replay,max_finite_parent_replay_error=max_finite_replay,
      max_constraint_defect=max_constraint,max_trace_model_residual=max_trace,
      minimum_DVN_singular_value=min_dvn,
      max_finite_coordinate_covariance_error=max(float(r['finite_coordinate_covariance_error']) for r in finite),
      max_finite_right_inverse_error=max(float(r['flow_right_inverse_error']) for r in finite),
      physical_window_end=max(float(r['xi_end']) for r in finite),
      original_clock_source_min=min(float(r['parent_f_source_norm']) for r in local),
      original_clock_source_max=max(float(r['parent_f_source_norm']) for r in local),
      parent=p['ancestor'],limitations=[
        'All sampled nodes and Jacobi maps are authenticated and confined to physical xi<=25.6; no new IVPs are integrated.',
        'An affine scaling theta->a theta+c with a>0 preserves the strict passive clock as a time-unit relabeling.',
        'A state-dependent redefinition theta->a theta+beta.q is a counterfactual new clock, not a passive coordinate relabeling.',
        'Under a coordinate relabeling of the same clock covector, the physical obstruction is invariant (tensorially, including dR/dxi).',
        'Rank one for mixed clocks is a kinematic consequence of admitting configuration-dependent time and controllable velocity components, not evidence of a physical release.',
        'The magnitude of the minimal vertical correction diverges as beta tends to zero: no uniform clock-selection stability is implied.',
        'Frozen external forcing, interpolated historical trajectories and tangent model limit physical interpretation.',
        'No material connection uniqueness, absolute clock identification, full closure or holonomy certification is claimed.'
      ])
    (OUT/'report.json').write_text(json.dumps(check_native(report),indent=2,allow_nan=False)+'\n')
    from plot_summary import plot
    plot(rows,local,finite,OUT)
    with (OUT/'SCIENTIFIC_REPORT_SERVER.md').open('w') as fd:
      fd.write('# Q550 v18.54g — Passive-clock rephasing rigidity and clock-definition sensitivity\n\n')
      fd.write('**'+decision+'**\n\n')
      fd.write(f"108 physical nodes, 1620 pointwise comparisons, 840 finite comparisons (168 archived Jacobi maps).\n\n")
      fd.write(f"All strict passive rescalings retain rank 0; all tested state-mixed clocks show rank 1. ")
      fd.write(f"Original physical-clock covariance error max {max_can:.3e}; redefined-clock covariance error max {max_cov:.3e}.\n\n")
      fd.write('A configuration-dependent time redefinition changes the physical clock convention and is **not** a material erasure of the original obstruction.\n')
    print('V1854G_FULL_PASS',decision,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true')
    ap.add_argument('--smoke-all',action='store_true')
    args=ap.parse_args()
    run(smoke=args.smoke or args.smoke_all,smoke_all=args.smoke_all)
