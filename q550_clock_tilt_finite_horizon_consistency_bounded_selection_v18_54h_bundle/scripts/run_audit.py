#!/usr/bin/env python3
"""Q550-v18.54h clock tilt finite-horizon and bounded-selection audit.

Uses the fully authenticated g->f->e->d->... Q550 genealogy. Only new IVPs
are linear 11D Jacobi matrix integrations along pre-existing nonlinear traces.
External forcing phase stays frozen under state variations.
"""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from clock_tilt_h import tilt_geometry,bounded_residual,path_monotonic,finite_rate,limit_bound
from parent_g import ROOT,CFG,load_parent_g
from clock_rephasing_v1854g_frozen import E
OUT=ROOT/'results'

def write_csv(name,rows):
 if not rows:raise RuntimeError('EMPTY_RESULTS '+name)
 cols=list(rows[0].keys())
 with (OUT/name).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=cols,extrasaction='raise');w.writeheader();w.writerows(rows)

def native(obj):
 if isinstance(obj,np.generic):return native(obj.item())
 if isinstance(obj,np.ndarray):return native(obj.tolist())
 if isinstance(obj,dict):return {str(k):native(v) for k,v in obj.items()}
 if isinstance(obj,(tuple,list)):return [native(x) for x in obj]
 if isinstance(obj,float) and not np.isfinite(obj):raise RuntimeError('NONFINITE_REPORT')
 return obj

def compute(smoke=False):
 with ExitStack() as stack:
  p=load_parent_g(stack)
  d=p['d'];zmod=p['zmod'];tangent=p['tangent'];torq=p['torque'];traces=p['traces']
  em=p['e_matrices'];params=zmod.CFG['parameters'];mx=float(params['m_x'])
  names=sorted(traces) if not smoke else ['original__shared']
  g_local={(r['case'],round(float(r['xi']),10),r['variant']):r for r in p['g_rows']}
  g_finite={(r['case'],round(float(r['xi']),10),round(float(r['h']),10),r['variant']):r for r in p['g_finite']}
  row_selection=[];row_bounded=[];row_mono=[];row_finite=[];row_fit=[];row_cases=[]
  max_parent_replay=0.;max_finite_replay=0.;max_linear_tolerance_discrepancy=0.;max_parent_phi_discrepancy=0.
  jacobi_ivps=0;old_phi_e_reused=0;max_trace=0.;nodes_total=0;finite_starts_total=0
  hvals=[float(h) for h in CFG['finite_horizons']];max_h=max(hvals)
  if len(CFG['finite_rtol'])!=len(CFG['finite_atol']):raise RuntimeError('SOLVER_TOLERANCES_INVALID')
  for case in names:
   xi,z,C,source=traces[case];z_of=CubicSpline(xi,z,axis=0,extrapolate=False)
   rule=case.split('__')[1];kappa=float(zmod.CFG['kappa_rules'][rule])
   phase,omega,diagnostic=zmod.phase_and_source(case,xi,z,source,torq)
   if diagnostic['max_source_10d_fit_error']>1e-6:raise RuntimeError('EXTERNAL_PHASE_RECONSTRUCTION_FAILED')
   case_selection=[];case_mono=[];case_finite=[]
   times=np.asarray(em[case+'__physical_local_times'],float)
   if len(times)!=18:raise RuntimeError('E_PARENT_PHYSICAL_NODES_INVALID')
   if smoke:times=times[:1]
   for t in times:
    t=float(t)
    if t<CFG['physical_xi_start']-1e-9 or t>CFG['physical_xi_end']+1e-9:raise RuntimeError('FORMAL_NODE_NOT_ALLOWED')
    zz=np.asarray(z_of(t),float);ph=float(phase(t))
    J=tangent.config_jacobian(zz,mx);DV=tangent.physical_velocity_jacobian(zz,mx)
    A=tangent.jacobian_11d(zz,ph,omega,kappa,params,torq)
    L0=d.lift_at(zz,ph,omega,kappa,params,torq,tangent,p['bgeom'],p['vgeom'],'cartesian')
    H=np.vstack((J,E));sing=np.linalg.svd(H,full_matrices=True)
    N=sing[2][6:,:].T
    if sing[1][-1]<1e-9 or N.shape!=(11,5):raise RuntimeError('VERTICAL_NULLSPACE_RANK')
    if np.linalg.norm(H@N)+np.linalg.norm(J@L0-np.eye(5))+np.linalg.norm(E@L0)>3e-8:
     raise RuntimeError('HORIZONTAL_CONSTRAINT')
    base=E@A@L0;dvn=DV@N
    rows_ref=[g_local.get((case,round(t,10),v)) for v in ('passive_identity','tilt_q1_p0p01','tilt_q5_p0p01')]
    if None in rows_ref:raise RuntimeError('G_PARENT_REPLAY_KEYS_MISSING')
    replay=abs(float(np.linalg.norm(base))-float(rows_ref[0]['clock_source_norm']))
    max_parent_replay=max(max_parent_replay,replay)
    if replay>2e-7:raise RuntimeError('G_CLOCK_SOURCE_REPLAY_FAILURE')
    nodes_total+=1
    for qidx in CFG['tilt_directions']:
     for sign in CFG['tilt_signs']:
      for eps in CFG['tilt_epsilon']:
       beta=np.zeros(5);beta[qidx-1]=float(sign)*float(eps)
       w=tilt_geometry(A,J,DV,L0,N,beta)
       if w['rank']!=1 or not np.isfinite(w['min_correction_norm']):raise RuntimeError('TILT_VERTICAL_RANK_INVALID')
       # Verified lower bound uniform in all beta orientations, conditioned on G from model
       bound=limit_bound(float(np.linalg.norm(base)),eps,np.linalg.norm(dvn),np.linalg.norm(DV@L0))
       if w['min_correction_norm']+1e-7<bound:raise RuntimeError('UNIFORM_LOWER_BOUND_VIOLATION')
       sel=dict(case=case,xi=t,direction=qidx,sign=sign,beta_norm=eps,
           clock_source_norm=w['source_norm'],vertical_control_norm=w['control_norm'],
           rank=w['rank'],minimum_correction_norm=w['min_correction_norm'],
           scaled_correction_epsilon_product=eps*w['min_correction_norm'],
           uniform_direction_lower_bound=bound,
           reference_clock_source_norm=float(np.linalg.norm(base)),
           DVN_fro=float(np.linalg.norm(dvn)),DV_L0_fro=float(np.linalg.norm(DV@L0)),
           cancellation_residual=w['minimal_corrected_source'],domain='physical_window_only')
       row_selection.append(sel);case_selection.append(sel)
       for cap in CFG['correction_caps']:
        res=bounded_residual(w['source_norm'],w['control_norm'],float(cap))
        row_bounded.append(dict(case=case,xi=t,direction=qidx,sign=sign,beta_norm=eps,
                  cap=cap,best_residual_under_cap=res,
                  exact_zero_possible_under_cap=(res<=1e-10),
                  min_correction_norm=w['min_correction_norm'],domain='physical_window_only'))
   # Physical clock monotonicity, along the trace, NOT a global clock-selecting theorem
   samples=np.linspace(CFG['physical_xi_start'],CFG['physical_xi_end'],CFG['monotonic_grid_nodes'])
   if smoke:samples=samples[:3]
   for t in samples:
    zz=np.asarray(z_of(float(t)),float);ph=float(phase(float(t)))
    rhs=tangent.rhs_material_xi(zz,ph,omega,kappa,params,torq)
    qdot=tangent.config_jacobian(zz,mx)@rhs
    theta_dot=float(rhs[10])
    if theta_dot<=0:raise RuntimeError('PARENT_THETA_CLOCK_NONMONOTONIC')
    speed=float(np.linalg.norm(qdot))
    safe_eps=theta_dot/speed if speed>0 else float('inf')
    row=dict(case=case,xi=float(t),theta_rate=theta_dot,q_speed=speed,
        sufficient_bound_epsilon=safe_eps if np.isfinite(safe_eps) else 1e300,
        uniform_tilt_0p1_margin=theta_dot-0.1*speed,
        min_tilt_q1_0p1_rate=min(path_monotonic(theta_dot,qdot,np.array([s*0.1,0,0,0,0])) for s in (-1,1)),
        min_tilt_q5_0p1_rate=min(path_monotonic(theta_dot,qdot,np.array([0,0,0,0,s*0.1])) for s in (-1,1)),
        domain='physical_window_only')
    row_mono.append(row);case_mono.append(row)
   archived=np.asarray(em[case+'__finite_xi_h_nfev'],float)
   oldphis=np.asarray(em[case+'__finite_phi_11d'],float)
   if archived.shape!=(28,3) or oldphis.shape!=(28,11,11):raise RuntimeError('PARENT_JACOBI_SHAPE')
   start_times=sorted(set(round(float(x),11) for x in archived[:,0]))
   if len(start_times)!=7:raise RuntimeError('PARENT_E_FINITE_STARTS_NOT_7')
   if smoke:start_times=start_times[:1]
   for t in start_times:
    finite_starts_total+=1
    if t<CFG['physical_xi_start']-1e-9 or t+max_h>CFG['physical_xi_end']+1e-9:
     raise RuntimeError('HORIZON_OUTSIDE_PHYSICAL_WINDOW')
    z0=np.asarray(z_of(t),float);ph0=float(phase(t))
    J0=tangent.config_jacobian(z0,mx);DV0=tangent.physical_velocity_jacobian(z0,mx)
    A0=tangent.jacobian_11d(z0,ph0,omega,kappa,params,torq)
    L0=d.lift_at(z0,ph0,omega,kappa,params,torq,tangent,p['bgeom'],p['vgeom'],'cartesian')
    H=np.vstack((J0,E));N=np.linalg.svd(H,full_matrices=True)[2][6:].T
    geom={name:tilt_geometry(A0,J0,DV0,L0,N,np.asarray(beta,float)) for name,beta in CFG['finite_beta_variants'].items()}
    by_old={(round(float(x[0]),11),round(float(x[1]),11)):oldphis[j] for j,x in enumerate(archived)}
    def ode(ti,flat):
     zz=np.asarray(z_of(ti),float)
     aa=tangent.jacobian_11d(zz,float(phase(ti)),omega,kappa,params,torq)
     return (aa@flat.reshape(11,11)).ravel()
    solutions=[]
    for lev,(rtol,atol) in enumerate(zip(CFG['finite_rtol'],CFG['finite_atol'])):
     sol=solve_ivp(ode,(t,t+max_h),np.eye(11).ravel(),method='DOP853',rtol=float(rtol),atol=float(atol),dense_output=True)
     jacobi_ivps+=1
     if not sol.success:raise RuntimeError('LINEAR_JACOBI_INTEGRATOR_FAILED '+str(sol.message))
     solutions.append(sol)
    for h in hvals:
     z1=np.asarray(z_of(t+h),float);J1=tangent.config_jacobian(z1,mx)
     phi1=solutions[0].sol(t+h).reshape(11,11)
     phi2=solutions[1].sol(t+h).reshape(11,11)
     drift=float(np.linalg.norm(phi1-phi2,ord='fro'))
     max_linear_tolerance_discrepancy=max(max_linear_tolerance_discrepancy,drift)
     old=by_old.get((round(t,11),round(h,11)))
     olddiff=float(np.linalg.norm(phi2-old,ord='fro')) if old is not None else None
     if old is not None:
      old_phi_e_reused+=1;max_parent_phi_discrepancy=max(max_parent_phi_discrepancy,olddiff)
     for lev,phi in enumerate((phi1,phi2)):
      for name,beta in CFG['finite_beta_variants'].items():
       gg=geom[name]
       vec,condition,right=finite_rate(phi,z1,J1,gg['L'],np.array(beta),h)
       localvec=np.asarray(gg['source'],float).ravel()
       vector_error=float(np.linalg.norm(vec-localvec))
       row=dict(case=case,xi=t,xi_end=t+h,h=h,solver_level=lev,
           rtol=CFG['finite_rtol'][lev],variant=name,
           beta_norm=float(np.linalg.norm(beta)),
           finite_rate_norm=float(np.linalg.norm(vec)),local_rate_norm=float(np.linalg.norm(localvec)),
           rate1=vec[0],rate2=vec[1],rate3=vec[2],rate4=vec[3],rate5=vec[4],
           vector_error=vector_error,
           norm_error=abs(float(np.linalg.norm(vec))-float(np.linalg.norm(localvec))),
           phi_cross_tolerance_difference=drift,
           archive_phi_fro_error='' if olddiff is None else olddiff,
           projected_condition=condition,right_inverse_error=right,
           domain='physical_window_only')
       row_finite.append(row);case_finite.append(row)
       if lev==1 and old is not None:
        akey=(case,round(t,10),round(h,10),name)
        ref=g_finite.get(akey)
        if ref is not None:
         vecold,_,_=finite_rate(old,z1,J1,gg['L'],np.array(beta),h)
         diff=abs(np.linalg.norm(vecold)-float(ref['clock_rate']))
         max_finite_replay=max(max_finite_replay,float(diff))
         if diff>2e-7:raise RuntimeError('PARENT_G_FINITE_REPLAY_INVALID '+name)
   for name in CFG['finite_beta_variants']:
    krows=[r for r in case_finite if r['variant']==name and r['solver_level']==1 and r['h'] in hvals[:4]]
    for t in start_times:
     rr=sorted([r for r in krows if abs(r['xi']-t)<1e-9],key=lambda x:x['h'])
     if len(rr)!=4:raise RuntimeError('EXTRAPOLATION_ROWS_MISSING')
     hh=np.array([r['h'] for r in rr]);Y=np.array([[r[f'rate{i}'] for i in range(1,6)] for r in rr])
     poly=np.stack([np.ones(len(hh)),hh,hh**2],axis=1)
     intercept=np.linalg.lstsq(poly,Y,rcond=None)[0][0]
     z0=np.asarray(z_of(t),float);J0=tangent.config_jacobian(z0,mx);DV0=tangent.physical_velocity_jacobian(z0,mx)
     A0=tangent.jacobian_11d(z0,float(phase(t)),omega,kappa,params,torq)
     L0=d.lift_at(z0,float(phase(t)),omega,kappa,params,torq,tangent,p['bgeom'],p['vgeom'],'cartesian')
     N=np.linalg.svd(np.vstack((J0,E)),full_matrices=True)[2][6:].T
     localvec=tilt_geometry(A0,J0,DV0,L0,N,np.array(CFG['finite_beta_variants'][name]))['source'].ravel()
     errors=np.maximum(np.array([r['vector_error'] for r in rr]),1e-30)
     order=np.polyfit(np.log(hh),np.log(errors),1)[0]
     row_fit.append(dict(case=case,xi=t,variant=name,
          extrapolated_vector_error=float(np.linalg.norm(intercept-localvec)),
          smallest_h_vector_error=float(errors[0]),
          empirical_log_error_slope=float(order),
          model_local_vector_norm=float(np.linalg.norm(localvec)),domain='physical_window_only'))
   print('V1854H_CASE',case,'nodes',len(times),'starts',len(start_times),
         'finite',len(case_finite),'clock_min',min(r['theta_rate'] for r in case_mono),flush=True)
   row_cases.append(dict(case=case,physical_nodes=len(times),jacobi_starts=len(start_times),
      minimum_theta_rate=min(r['theta_rate'] for r in case_mono),
      minimum_uniform_tilt_0p1_margin=min(r['uniform_tilt_0p1_margin'] for r in case_mono),
      sufficient_monotone_tilt_bound=min(r['sufficient_bound_epsilon'] for r in case_mono),
      minimum_vertical_correction=min(r['minimum_correction_norm'] for r in case_selection),
      maximum_vertical_correction=max(r['minimum_correction_norm'] for r in case_selection),
      max_finite_vector_error=max(r['vector_error'] for r in case_finite),domain='physical_window_only'))
  if smoke:
   print('V1854H_AUTHENTIC_SMOKE_PASS',nodes_total,'nodes',jacobi_ivps,'Jacobi IVPs',flush=True)
   return
  OUT.mkdir(exist_ok=True)
  for name,rows in [('physical_window_bounded_clock_tilt_selection.csv',row_selection),
                    ('physical_window_cap_constrained_clock_residuals.csv',row_bounded),
                    ('physical_window_clock_monotonicity.csv',row_mono),
                    ('physical_window_jacobi_horizon_refinement.csv',row_finite),
                    ('physical_window_finite_extrapolation.csv',row_fit),
                    ('physical_window_case_summary.csv',row_cases)]:write_csv(name,rows)
  if (len(row_selection),len(row_bounded),len(row_mono),len(row_finite),len(row_fit),jacobi_ivps)!=\
       (3024,12096,774,2688,168,84):
   raise RuntimeError('FULL_RESULT_CARDINALITY_MISMATCH '+str((len(row_selection),len(row_bounded),len(row_mono),len(row_finite),len(row_fit),jacobi_ivps)))
  min_clock=float(min(r['theta_rate'] for r in row_mono))
  min_margin=float(min(r['uniform_tilt_0p1_margin'] for r in row_mono))
  min_eps=float(min(r['sufficient_bound_epsilon'] for r in row_mono))
  for v in row_finite:
   if v['xi_end']>CFG['physical_xi_end']+1e-9:raise RuntimeError('FORMAL_WINDOW_LEAK')
  bydirections={}
  for q in CFG['tilt_directions']:
   sub=[r for r in row_selection if r['direction']==q]
   bydirections[f'q{q}']=dict(min_scaled_correction=min(r['scaled_correction_epsilon_product'] for r in sub),max_scaled_correction=max(r['scaled_correction_epsilon_product'] for r in sub))
  decision=('CLOCK_REDEFINITION_MONOTONICITY_CONDITIONAL__BOUNDED_VERTICAL_SELECTION_OBSTRUCTED_NEAR_PASSIVE_CLOCK__'
            'FINITE_HORIZON_TANGENT_CONSISTENCY_DIAGNOSTIC__NO_UNIQUE_MATERIAL_CLOCK')
  rep=dict(version='Q550-v18.54h',decision=decision,n_cases=6,n_physical_local_nodes=nodes_total,
        n_tilt_selection_rows=len(row_selection),n_bounded_cap_rows=len(row_bounded),
        n_monotonicity_rows=len(row_mono),n_finite_refinement_rows=len(row_finite),
        n_finite_extrapolations=len(row_fit),n_finite_starts=finite_starts_total,
        n_new_linear_jacobi_ivps=jacobi_ivps,n_new_nonlinear_ivps=0,
        n_old_jacobi_comparisons=old_phi_e_reused,
        max_parent_g_local_replay_difference=max_parent_replay,
        max_parent_g_finite_replay_difference=max_finite_replay,
        max_reintegrated_vs_old_jacobi_fro=max_parent_phi_discrepancy,
        max_linear_ivp_tolerance_difference=max_linear_tolerance_discrepancy,
        min_clock_rate=min_clock,min_monotonic_uniform_margin_at_epsilon_0p1=min_margin,
        sufficient_monotonic_epsilon_bound_on_dense_grid=min_eps,
        min_finite_endpoint=min(r['xi_end'] for r in row_finite),max_finite_endpoint=max(r['xi_end'] for r in row_finite),
        clock_scaled_correction_by_direction=bydirections,ancestor=p['ancestor'],
        limitations=['Monotonicity is checked only on the interpolated, authenticated physical traces; it does not establish positivity on arbitrary perturbed trajectories.',
        'A new clock tau=theta+beta.q is a state-mixed counterfactual definition, not a passive relabeling of original material time.',
        'Bounded selection uses declared Euclidean vertical norms; uniform lower bound is conditional on that norm and the given 11D tangent model.',
        'The reconstructed external phase is trace-conditioned and frozen when differentiating the physical state.',
        'New linear Jacobi IVPs are permitted; no nonlinear physical IVPs are integrated.',
        'Old archived Jacobi maps are a reference with their original integration convention; mismatch is reported rather than masked.',
        'No unique physical clock or material connection, global time monotonicity, holonomy, or full state closure is claimed.'])
  (OUT/'report.json').write_text(json.dumps(native(rep),indent=2,allow_nan=False)+'\n')
  # Explicit plot module path avoids the 54g/54f name collision.
  import importlib.util
  spec=importlib.util.spec_from_file_location('q550_1854h_unique_plotter',ROOT/'scripts/plot_h.py')
  mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  mod.plot(row_selection,row_bounded,row_mono,row_finite,row_fit,OUT)
  lines=['# Q550 v18.54h — Clock-Tilt Finite-Horizon Consistency & Bounded-Selection Audit','',
   '**Decision:** '+decision,'',f'Authenticated physical cases: 6; nodes: {nodes_total}; new *linear* Jacobi IVPs: {jacobi_ivps}; new nonlinear IVPs: 0.','',
   f'Minimum physical theta rate: {min_clock:.9g}; uniform epsilon=0.1 monotonic margin: {min_margin:.9g}.',
   f'Sufficient data-scoped epsilon bound: {min_eps:.9g}.',
   f'Max two-tolerance Jacobi matrix difference: {max_linear_tolerance_discrepancy:.5e}.',
   f'Max reconstructed vs archived e Jacobi matrix difference: {max_parent_phi_discrepancy:.5e}.','',
   'Bounds are conditional on the declared model, vertical metric and physical-window interpolation. State-mixed clocks are counterfactual observables.','',
   'Compare the vector-level h->0 results and the norm-level results separately; a finite-h discrepancy is not automatically a material dynamical effect.']
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(lines)+'\n')
  print('V1854H_FULL_PASS',decision,flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--preflight',action='store_true')
 args=ap.parse_args()
 if args.preflight:
  with ExitStack() as s:load_parent_g(s,light=True)
  print('V1854H_PARENT_PREFLIGHT_PASS',flush=True)
 else:compute(smoke=args.smoke)
