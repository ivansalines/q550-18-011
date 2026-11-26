#!/usr/bin/env python3
"""Q550-v18.54h-r1: rectify local xi-clock gradients using authenticated h data.
NO Jacobi and NO nonlinear integrations are performed; finite vectors come
byte-exactly from the parent v18.54h CSV. Parent genealogy is authenticated.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from pathlib import Path
from contextlib import ExitStack
from collections import defaultdict
import numpy as np
from scipy.interpolate import CubicSpline
from parent_h import ROOT,CFG,parent
from clock_gradient_r1 import E,corrected_gradient,audit_clock,finite_vector_from_archived,bounded_residual,uniform_lower_bound
OUT=ROOT/'results'

def asnative(a):
 if isinstance(a,np.generic):return asnative(a.item())
 if isinstance(a,np.ndarray):return asnative(a.tolist())
 if isinstance(a,dict):return {str(k):asnative(v) for k,v in a.items()}
 if isinstance(a,(list,tuple)):return [asnative(x) for x in a]
 if isinstance(a,float) and not np.isfinite(a):raise RuntimeError('NONFINITE_REPORT')
 return a

def output_csv(name,rows):
 if not rows:raise RuntimeError('EMPTY_OUTPUT '+name)
 with (OUT/name).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),extrasaction='raise');w.writeheader();w.writerows(rows)

def r10(x):return round(float(x),10)

def build(smoke=False):
 with ExitStack() as stack:
  p=parent(stack)
  zmod=p['zmod'];tangent=p['tangent'];torque=p['torque'];traces=p['traces'];d=p['d']
  params=zmod.CFG['parameters'];mx=float(params['m_x'])
  oldsel={(r['case'],r10(r['xi']),int(r['direction']),int(r['sign']),r10(r['beta_norm'])):r for r in p['h_selection']}
  oldbound={(r['case'],r10(r['xi']),int(r['direction']),int(r['sign']),r10(r['beta_norm']),r10(r['cap'])):r for r in p['h_bounded']}
  oldfit={(r['case'],r10(r['xi']),r['variant']):r for r in p['h_fit']}
  finite=defaultdict(list)
  for r in p['h_finite']:finite[(r['case'],r10(r['xi']))].append(r)
  tnodes=defaultdict(set)
  for r in p['h_selection']:tnodes[r['case']].add(r10(r['xi']))
  gradrows=[];selection=[];caprows=[];finiterows=[];frows=[];source_rows=[];summary=[]
  max_fd=0.;max_fd_rel=0.;max_cov=0.;max_old_replay=0.;max_monotone_parent=0.
  no_ivp=0
  names=sorted(traces) if not smoke else ['original__shared']
  for case in names:
   xi,z,C,source=traces[case]
   z_of=CubicSpline(xi,z,axis=0,extrapolate=False)
   kappa=float(zmod.CFG['kappa_rules'][case.split('__')[1]])
   phase,omega,diagnostic=zmod.phase_and_source(case,xi,z,source,torque)
   if diagnostic['max_source_10d_fit_error']>1e-6:raise RuntimeError('EXTERNAL_PHASE_INVALID')
   nodes=sorted(tnodes[case]);starts=sorted({t for c,t in finite if c==case})
   if len(nodes)!=18 or len(starts)!=7:raise RuntimeError('PARENT_H_TIME_CARDINALITY '+case)
   if smoke:nodes=nodes[:1];starts=starts[:1]
   # Parent h monotonicity is preserved without mutation; source hash remains in parent manifest.
   for r in (x for x in p['h_monotonic'] if x['case']==case):
    if float(r['uniform_tilt_0p1_margin'])<=0:raise RuntimeError('H_MONOTONICITY_FALSE')
    max_monotone_parent=max(max_monotone_parent,0.)
   def state(t):
    zz=np.asarray(z_of(t),float);ph=float(phase(t))
    rhs=tangent.rhs_material_xi(zz,ph,omega,kappa,params,torque)
    A=tangent.jacobian_11d(zz,ph,omega,kappa,params,torque)
    J=tangent.config_jacobian(zz,mx)
    DV=tangent.physical_velocity_jacobian(zz,mx)
    L0=d.lift_at(zz,ph,omega,kappa,params,torque,tangent,p['bgeom'],p['vgeom'],'cartesian')
    H=np.vstack((J,E));u,sv,vh=np.linalg.svd(H,full_matrices=True)
    N=vh[6:].T
    if sv[-1]<1e-9 or N.shape!=(11,5):raise RuntimeError('VERTICAL_NULLSPACE_RANK')
    if np.linalg.norm(H@N)+np.linalg.norm(J@L0-np.eye(5))+np.linalg.norm(E@L0)>3e-8:
     raise RuntimeError('PARENT_LIFT_INVALID')
    s=float(rhs[10]);qrate=J@rhs;V=qrate/s
    if s<=0:raise RuntimeError('NONMONOTONIC_ORIGINAL_CLOCK')
    DQ=corrected_gradient(A,DV,V,s)
    return dict(z=zz,phase=ph,rhs=rhs,A=A,J=J,DV=DV,DQ=DQ,L0=L0,N=N,s=s,V=V)
   cache={}
   for t in sorted(set(nodes)|set(starts)):
    if t<CFG['physical_xi_start']-1e-9 or t>CFG['physical_xi_end']+1e-9:
     raise RuntimeError('OUTSIDE_PHYSICAL_WINDOW')
    cache[t]=state(t)
   for t in nodes:
    st=cache[t];zz=st['z'];ph=st['phase'];DQ=st['DQ'];DV=st['DV'];A=st['A'];J=st['J'];N=st['N'];L0=st['L0']
    def direct_qdot(zv):
     return tangent.config_jacobian(zv,mx)@tangent.rhs_material_xi(zv,ph,omega,kappa,params,torque)
    fd_errors=[]
    for hh in CFG['fd_steps']:
     eye=np.eye(11)
     num=np.column_stack([(direct_qdot(zz+hh*eye[k])-direct_qdot(zz-hh*eye[k]))/(2*hh) for k in range(11)])
     err=float(np.linalg.norm(num-DQ,'fro'))
     fd_errors.append(err)
     max_fd=max(max_fd,err)
     max_fd_rel=max(max_fd_rel,err/max(1.,float(np.linalg.norm(DQ,'fro'))))
    if max(fd_errors)>2e-6:raise RuntimeError('INDEPENDENT_FD_GRADIENT_FAILURE '+case+' '+str(t)+' '+str(fd_errors))
    c0=float(np.linalg.norm(E@A@L0))
    null=float(np.linalg.norm(E@A@N))
    if null>1e-7 or c0<1:raise RuntimeError('ORIGINAL_CLOCK_OBSTRUCTION_REPLAY')
    gradrows.append(dict(case=case,xi=t,clock_rate_xi=st['s'],material_DV_fro=float(np.linalg.norm(DV)),
      xi_DQ_fro=float(np.linalg.norm(DQ)),material_to_xi_gradient_delta=float(np.linalg.norm(DQ-DV)),
      fd_1e5_fro=fd_errors[0],fd_3e6_fro=fd_errors[1],
      baseline_source_norm=c0,vertical_original_clock_control_norm=null,domain='physical_window_only'))
    for qidx in (1,5):
     for sign in (-1,1):
      for eps in (0.1,0.03,0.01,0.003,0.001,0.0003,0.0001):
       beta=np.zeros(5);beta[qidx-1]=sign*eps
       w=audit_clock(A,J,DV,DQ,L0,N,beta)
       key=(case,r10(t),qidx,sign,r10(eps))
       ref=oldsel.get(key)
       if ref is None:raise RuntimeError('H_SELECTION_MISSING')
       dd=abs(w['old_source_norm']-float(ref['clock_source_norm']))
       max_old_replay=max(max_old_replay,dd)
       if dd>2e-7:raise RuntimeError('PARENT_H_SELECTION_SOURCE_REPLAY_FAILURE '+str(dd))
       if w['rank']!=1 or w['minimum_correction_norm'] is None:
        raise RuntimeError('CORRECTED_CLOCK_RANK_LOSS')
       bound=uniform_lower_bound(c0,eps,float(np.linalg.norm(DQ@N)),float(np.linalg.norm(DQ@L0)))
       if w['minimum_correction_norm']+1e-6<bound:
        raise RuntimeError('CORRECTED_UNIFORM_BOUND_VIOLATION')
       max_cov=max(max_cov,w['maximum_covariance_defect'])
       row=dict(case=case,xi=t,direction=qidx,sign=sign,beta_norm=eps,
        old_material_source_norm=w['old_source_norm'],corrected_xi_source_norm=w['source_norm'],
        original_h_minimum_correction_norm=float(ref['minimum_correction_norm']),
        corrected_minimum_correction_norm=w['minimum_correction_norm'],
        scaled_epsilon_times_correction=eps*w['minimum_correction_norm'],
        old_material_control_norm=float(ref['vertical_control_norm']),
        corrected_xi_control_norm=w['control_norm'],corrected_rank=w['rank'],
        corrected_bound=bound,covariance_defect=w['maximum_covariance_defect'],
        corrected_cancellation_residual=w['cancellation_residual'],domain='physical_window_only')
       selection.append(row)
       for cap in (1.,10.,100.,1000.):
        oldc=oldbound.get((*key,r10(cap)))
        if oldc is None:raise RuntimeError('H_CAP_ROW_MISSING')
        caprows.append(dict(case=case,xi=t,direction=qidx,sign=sign,beta_norm=eps,cap=cap,
          parent_h_best_residual=float(oldc['best_residual_under_cap']),
          corrected_best_residual=bounded_residual(w['source_norm'],w['control_norm'],cap),
          corrected_exact_zero_under_cap=bounded_residual(w['source_norm'],w['control_norm'],cap)<=1e-10,
          corrected_minimum_correction_norm=w['minimum_correction_norm'],domain='physical_window_only'))
   for t in starts:
    st=cache[t];A=st['A'];J=st['J'];DQ=st['DQ'];DV=st['DV'];L0=st['L0'];N=st['N']
    sources={};old_sources={}
    for name,beta in CFG['tilt_variant_vectors'].items():
     w=audit_clock(A,J,DV,DQ,L0,N,beta)
     sources[name]=w['source'];old_sources[name]=w['old_source']
     source_rows.append(dict(case=case,xi=t,variant=name,
      old_material_source1=w['old_source'][0],old_material_source2=w['old_source'][1],
      old_material_source3=w['old_source'][2],old_material_source4=w['old_source'][3],old_material_source5=w['old_source'][4],
      corrected_xi_source1=w['source'][0],corrected_xi_source2=w['source'][1],
      corrected_xi_source3=w['source'][2],corrected_xi_source4=w['source'][3],corrected_xi_source5=w['source'][4],
      source_delta_norm=float(np.linalg.norm(w['source']-w['old_source'])),
      domain='physical_window_only'))
    for r in finite[(case,t)]:
     vec=finite_vector_from_archived(r)
     new=sources[r['variant']]
     err=float(np.linalg.norm(vec-new))
     old=float(r['vector_error'])
     h=float(r['h']); end=float(r['xi_end'])
     if end>CFG['physical_xi_end']+1e-9:raise RuntimeError('FORMAL_CLOCK_HORIZON')
     newrow=dict(case=case,xi=t,xi_end=end,h=h,solver_level=int(r['solver_level']),
       variant=r['variant'],beta_norm=float(r['beta_norm']),
       parent_h_old_vector_error=old,corrected_xi_vector_error=err,
       source_delta_norm=float(np.linalg.norm(new-old_sources[r['variant']])),
       old_local_rate_norm=float(r['local_rate_norm']),corrected_local_rate_norm=float(np.linalg.norm(new)),
       finite_rate1=vec[0],finite_rate2=vec[1],finite_rate3=vec[2],finite_rate4=vec[3],finite_rate5=vec[4],
       delta_rate_from_old_error=err-old,
       jacobi_archive_tolerance_difference=float(r['phi_cross_tolerance_difference']),
       original_rate_hash_protected=True,domain='physical_window_only')
     finiterows.append(newrow)
    for name in CFG['tilt_variant_vectors']:
     sub=[r for r in finite[(case,t)] if r['variant']==name and int(r['solver_level'])==1 and float(r['h'])<=0.004+1e-10]
     sub=sorted(sub,key=lambda r:float(r['h']))
     if len(sub)!=4:raise RuntimeError('EXTRAPOLATION_FOUR_H_MISSING')
     hs=np.array([float(r['h']) for r in sub]); vectors=np.stack([finite_vector_from_archived(r) for r in sub])
     mat=np.stack([np.ones(len(hs)),hs,hs**2],axis=1)
     intercept=np.linalg.lstsq(mat,vectors,rcond=None)[0][0]
     corrected=sources[name]
     oldfitrow=oldfit.get((case,r10(t),name))
     if oldfitrow is None:raise RuntimeError('OLD_FIT_MISSING')
     e0=float(np.linalg.norm(vectors[0]-corrected)); old0=float(oldfitrow['smallest_h_vector_error'])
     errors=np.maximum([np.linalg.norm(vec-corrected) for vec in vectors],1e-30)
     slope=float(np.polyfit(np.log(hs),np.log(errors),1)[0])
     frows.append(dict(case=case,xi=t,variant=name,
      parent_h_extrapolated_error=float(oldfitrow['extrapolated_vector_error']),
      corrected_xi_extrapolated_error=float(np.linalg.norm(intercept-corrected)),
      parent_h_smallest_h_error=old0,corrected_xi_smallest_h_error=e0,
      corrected_small_h_empirical_order=slope,
      finite_h_values='0.0005|0.001|0.002|0.004',domain='physical_window_only'))
   ssel=[r for r in selection if r['case']==case]
   fs=[r for r in frows if r['case']==case]
   summary.append(dict(case=case,nodes=len(nodes),finite_starts=len(starts),
    max_independent_fd_gradient_error=max(r['fd_1e5_fro'] for r in gradrows if r['case']==case),
    minimum_scaled_q1_correction=min(r['scaled_epsilon_times_correction'] for r in ssel if r['direction']==1),
    maximum_scaled_q5_correction=max(r['scaled_epsilon_times_correction'] for r in ssel if r['direction']==5),
    max_corrected_finite_extrapolation_error=max(r['corrected_xi_extrapolated_error'] for r in fs),
    domain='physical_window_only'))
   print('V1854HR1_CASE',case,'physical_nodes',len(nodes),'finite_starts',len(starts),flush=True)
  if smoke:
   if len(gradrows)!=1 or len(frows)!=4:raise RuntimeError('AUTHENTIC_SMOKE_MISSING')
   print('V1854HR1_AUTHENTIC_SMOKE_PASS',len(gradrows),'node',len(frows),'finite fits',flush=True)
   return
  if [len(x) for x in (gradrows,selection,caprows,source_rows,finiterows,frows,summary)]!=[108,3024,12096,168,2688,168,6]:
   raise RuntimeError('R1_CARDINALITY '+str([len(x) for x in (gradrows,selection,caprows,source_rows,finiterows,frows,summary)]))
  OUT.mkdir(parents=True,exist_ok=True)
  for name,rows in [('physical_window_xi_gradient_fd_nodes.csv',gradrows),
                    ('physical_window_corrected_bounded_selection.csv',selection),
                    ('physical_window_corrected_cap_residuals.csv',caprows),
                    ('physical_window_corrected_local_sources.csv',source_rows),
                    ('physical_window_corrected_jacobi_vector_limits.csv',finiterows),
                    ('physical_window_corrected_finite_extrapolation.csv',frows),
                    ('physical_window_case_summary.csv',summary)]:output_csv(name,rows)
  mini={}
  for variant in CFG['tilt_variant_vectors']:
   hrows=[r for r in finiterows if r['variant']==variant and r['solver_level']==1 and abs(r['h']-0.0005)<1e-12]
   fits=[r for r in frows if r['variant']==variant]
   mini[variant]=dict(n=len(hrows),mean_parent_h_smallest_error=float(np.mean([r['parent_h_old_vector_error'] for r in hrows])),
    mean_corrected_smallest_error=float(np.mean([r['corrected_xi_vector_error'] for r in hrows])),
    mean_corrected_extrapolation_error=float(np.mean([r['corrected_xi_extrapolated_error'] for r in fits])),
    mean_parent_h_extrapolation_error=float(np.mean([r['parent_h_extrapolated_error'] for r in fits])),
    median_corrected_small_h_order=float(np.median([r['corrected_small_h_empirical_order'] for r in fits])))
  q1=mini['tilt_q1_p0p01']
  closure=(q1['mean_corrected_smallest_error']<0.2*q1['mean_parent_h_smallest_error'] and
           q1['mean_corrected_extrapolation_error']<2e-4)
  decision=('MATERIAL_TO_XI_CLOCK_GRADIENT_RECONCILED__FINITE_HORIZON_VECTOR_CLOSURE_PASS__'
            if closure else 'MATERIAL_TO_XI_CLOCK_GRADIENT_RECONCILED__FINITE_HORIZON_VECTOR_RESIDUAL_REMAINS__')+'NO_UNIQUE_MATERIAL_CLOCK'
  parenthash=CFG['parent_h_sha256']
  rep=dict(version='Q550-v18.54h-r1',decision=decision,n_cases=6,n_physical_nodes=108,
   n_corrected_selection_rows=3024,n_corrected_cap_rows=12096,n_clock_source_rows=168,
   n_finite_rows_reused=2688,n_corrected_fits=168,n_new_linear_jacobi_ivps=0,n_new_nonlinear_ivps=0,
   original_h_sendback_sha256=parenthash,
   original_h_physical_monotonicity_unchanged=True,
   original_h_jacobi_vectors_unchanged=True,
   max_independent_gradient_fd_fro=max_fd,max_independent_gradient_fd_relative=max_fd_rel,
   max_clock_coordinate_covariance_defect=max_cov,
   max_parent_h_material_gradient_replay_difference=max_old_replay,
   corrected_finite_closure_threshold_satisfied=closure,
   finite_error_comparison=mini,
   min_physical_xi=13.05,max_finite_endpoint=max(r['xi_end'] for r in finiterows),
   ancestor=p['ancestor'],limitations=[
    'Original parent h inputs, historical finite rates and all 84 old Jacobi IVPs are preserved, not recomputed.',
    'The xi-clock derivative uses d_z[(omega/x)V]=(omega/x) d_z V + V tensor d_z(omega/x), with external forcing phase held fixed.',
    'Corrected source, correction coefficients and bounds are conditional on the stated 11D model, Euclidean vertical norm, and chosen clock definition.',
    'Finite vectors are the original archived h CSV values; only local source comparisons and derived diagnostics are recomputed.',
    'No inference of a unique material clock, physical connection, global monotonicity, material holonomy or full state closure.',
    'Only authenticated physical times xi<=25.6 are considered; no formal continuation.'])
  (OUT/'report.json').write_text(json.dumps(asnative(rep),indent=2,ensure_ascii=False,allow_nan=False)+'\n')
  from plot_r1 import plot
  plot(gradrows,selection,finiterows,mini,OUT)
  lines=['# Q550 — v18.54h-r1: Material-to-xi Clock-Gradient Reconciliation & Finite-Horizon Closure Audit','',
   '**Decision:** `'+decision+'`','',
   'This is a corrective audit of the original v18.54h data. It does not re-integrate Jacobi or nonlinear trajectories.','',
   '## Verified calculus','',
   '`D_z(dq/dxi) = s D_z(V) + V tensor D_z(s), s=omega/x, D_z(s)=E A`.','',
   f'Independent finite differences over 108 physical nodes: max Frobenius difference `{max_fd:.6e}`.','',
   f'Clock-coordinate covariance defect: `{max_cov:.6e}`.','',
   '## Reused finite-vector checks','']
  for key,val in mini.items():
   lines.append(f"- `{key}`: old mean smallest-h vector error {val['mean_parent_h_smallest_error']:.7g}; corrected {val['mean_corrected_smallest_error']:.7g}; corrected mean extrapolated error {val['mean_corrected_extrapolation_error']:.7g}.")
  lines+=['','## Scientific limits','',
   'Preserved: monotonicity along the authenticated physical traces, original clock obstruction, rank-one for nonzero mixed tilt and its singular bounded correction under declared norms.',
   'Recomputed: numeric mixed-clock source, compensation coefficients, finite-h closure and covariance using the xi gradient.',
   'No model-independent material clock uniqueness is claimed.']
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(lines)+'\n')
  print('V1854HR1_FULL_PASS',decision,'finite vectors reused',len(finiterows),'new linear IVPs',no_ivp,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--preflight',action='store_true')
 args=ap.parse_args()
 if args.preflight:
  with ExitStack() as stack:parent(stack,light=True)
  print('V1854HR1_PARENT_PREFLIGHT_PASS')
 else:build(smoke=args.smoke)
