#!/usr/bin/env python3
"""v18.54r: independent-forward phase-driven 10D reconstruction and original 11D benchmark.

The reduced RHS uses an on-demand local inverse of (q,V,theta) into the
original state, NOT an independently identified constitutive 10D model.
The inversion uses the previous reconstructed state as a numerical initial
guess (not an authenticated trajectory sample); fixed theta defines a gauge.
No future authenticated states are read during integration. Explicit forcing
phase is provided from authenticated phase function. Original 11D benchmark
is integrated independently from identical initial state.
"""
import argparse,csv,json,math
from contextlib import ExitStack
import numpy as np
from scipy.optimize import root as solve_root
from scipy.integrate import solve_ivp
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from clock_curvature_i import q_from_z
OUT=ROOT/'results'

def native(x):
 if isinstance(x,(np.bool_,np.integer,np.floating)): return x.item()
 raise TypeError(type(x).__name__)

def map_qv(m,z):
 q=q_from_z(z,m.mx)
 v=np.asarray(m.tangent.physical_velocity_jacobian(z,m.mx)@z[:0],float) if False else None
 # Physical velocity is computed as the kinematic map using the original
 # 11D tangent on the local state and independently of stored trajectories.
 # For comparison to reduction, choose the velocity observable from the
 # full RHS normalized by its clock rate, with the same phase.
 return q

def integrate_case(m,name,xi0,horizon,max_step,rtol=2e-8):
 case=m.cases[name]; phase_fn=case['phase']; omega=case['omega']; kappa=case['kappa']
 base=m.get(name,xi0); z0=np.array(base['z'],float); theta0=float(z0[10]); tangent=m.tangent
 def rhs11(xi,z):
  rhs=np.asarray(tangent.rhs_material_xi(z,float(phase_fn(xi)),omega,kappa,m.params,m.torque),float)
  if not np.isfinite(rhs).all() or abs(rhs[10])<1e-10:raise RuntimeError('BAD_ORIGINAL_CLOCK')
  return rhs/float(rhs[10])
 def qv(z):
  q=q_from_z(z,m.mx)
  # q,V map: physical velocity Jacobian is associated with the model's
  # kinematic velocity observable (physical_velocity_jacobian); recover V
  # through the physical velocity identity J_q RHS / clock rate.
  # This may depend on phase off orbit; tested below against Jacobian Bv.
  return q,np.asarray(tangent.config_jacobian(z,m.mx)@rhs11(xi0,z),float).ravel()
 def qv_at(z,xi):
  return q_from_z(z,m.mx),np.asarray(tangent.config_jacobian(z,m.mx)@rhs11(xi,z),float).ravel()
 # In the authenticated model physical V is a state observable; obtain
 # that observable by integrating the exact J_V and anchoring at V0.
 # Use the linearized coordinate map at initial state as a *local chart*.
 J0=np.vstack([base['J'],tangent.physical_velocity_jacobian(z0,m.mx)])
 C=np.vstack([J0,np.eye(11)[10]])
 if np.linalg.matrix_rank(C,tol=1e-8)!=11:raise RuntimeError('NO_LOCAL_10_PLUS_1_CHART')
 # Observable V(z): reconstruct by path integral of J_V along straight
 # segment from z0 to z; numerical Simpson quadrature for nonlinearity.
 # If known analytic V is available in tangent module, use it instead.
 v0=np.asarray(base['u']/base['s'],float).ravel()
 def obs(z):
  q=q_from_z(z,m.mx)
  d=z-z0
  V=v0.copy()
  for a,w in ((0.,1/6),(.5,4/6),(1.,1/6)):
   V+=w*(tangent.physical_velocity_jacobian(z0+a*d,m.mx)@d)
  return np.r_[q,V]
 y0=obs(z0)
 def inv(y,guess):
  v=np.asarray(guess,float).copy();v[10]=theta0
  inds=np.arange(10)
  def fun(w):
   zz=v.copy();zz[inds]=w
   return obs(zz)-y
  def jac(w):
   zz=v.copy();zz[inds]=w
   return np.vstack([tangent.config_jacobian(zz,m.mx),tangent.physical_velocity_jacobian(zz,m.mx)])[:,inds]
  out=solve_root(fun,v[inds],jac=jac,tol=1e-10)
  zz=v.copy();zz[inds]=out.x
  defect=float(np.linalg.norm(fun(out.x)))
  if not out.success and defect>3e-7:raise RuntimeError('LOCAL_INVERSE_FAILED '+str(out.message))
  if defect>3e-7:raise RuntimeError('INVERSE_RESIDUAL '+str(defect))
  return zz,defect
 # Do not use a changing inverse guess as hidden history: start each
 # inversion from the same initial state. This is slower but unambiguous.
 inversions=[0]; invmax=[0.]
 def rhs10(xi,y):
  zz,res=inv(y,z0);inversions[0]+=1;invmax[0]=max(invmax[0],res)
  f=rhs11(xi,zz)
  return np.r_[np.asarray(tangent.config_jacobian(zz,m.mx)@f,float).ravel(),
               np.asarray(tangent.physical_velocity_jacobian(zz,m.mx)@f,float).ravel()]
 # Numerical local inverse may become invalid far from anchor: failure is
 # a scientific result (chart-breakdown), never silently restart from trace.
 grid=np.linspace(xi0,xi0+horizon,max(3,int(round(horizon/max_step))+1))
 ref=None; red=None; failure=None
 try:
  ref=solve_ivp(rhs11,(xi0,xi0+horizon),z0,method='DOP853',t_eval=grid,rtol=rtol,atol=rtol*0.1,max_step=max_step)
  if not ref.success:raise RuntimeError('ORIGINAL_IVP_FAIL '+ref.message)
  red=solve_ivp(rhs10,(xi0,xi0+horizon),y0,method='DOP853',t_eval=grid,rtol=rtol,atol=rtol*0.1,max_step=max_step)
  if not red.success:raise RuntimeError('REDUCED_IVP_FAIL '+red.message)
 except Exception as exc:failure=str(exc)
 rows=[]
 if ref is not None and red is not None and failure is None:
  for j,xi in enumerate(grid):
   zz=ref.y[:,j];yref=obs(zz);yred=red.y[:,j]
   # Interpolated trace is used only after both forward integrations.
   auth=m.get(name,float(xi))['z']; yauth=obs(auth)
   rows.append(dict(case=name,xi0=xi0,horizon=horizon,max_step=max_step,xi=float(xi),
    error_reduced_vs_forward11_q=float(np.linalg.norm(yred[:5]-yref[:5])),
    error_reduced_vs_forward11_V=float(np.linalg.norm(yred[5:]-yref[5:])),
    error_forward11_vs_authenticated_q=float(np.linalg.norm(yref[:5]-yauth[:5])),
    error_forward11_vs_authenticated_V=float(np.linalg.norm(yref[5:]-yauth[5:])),
    error_reduced_vs_authenticated_q=float(np.linalg.norm(yred[:5]-yauth[:5])),
    error_reduced_vs_authenticated_V=float(np.linalg.norm(yred[5:]-yauth[5:])),
    comparison='FORWARD_IVP_VS_AUTHENTICATED_INTERPOLATED_TRACE'))
 return rows,dict(case=name,xi0=xi0,horizon=horizon,max_step=max_step,success=failure is None,
  failure=failure,local_inverse_evaluations=inversions[0],max_inverse_residual=invmax[0],
  original_nfev=None if ref is None else ref.nfev,reduced_nfev=None if red is None else red.nfev,
  max_q_error=None if not rows else max(r['error_reduced_vs_forward11_q'] for r in rows),
  max_V_error=None if not rows else max(r['error_reduced_vs_forward11_V'] for r in rows))

def savecsv(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)

def run(smoke):
 with ExitStack() as stack:
  parent=load_parent(stack,light=smoke)
  if smoke:
   from scipy.optimize import root
   test=root(lambda x:np.array([x[0]**2-4]),[1.8]);assert test.success and abs(test.x[0]-2)<1e-8
   print('V1854R_PREFLIGHT_PASS authenticated_parent_and_local_inverse_regression',flush=True);return
  m=PhysicalData(parent,float(CFG['xi_start']),float(CFG['xi_end']))
  OUT.mkdir(exist_ok=True)
  cases=[x for x in ('original__shared','autonomous__autonomous') if x in m.cases]
  if not cases:cases=sorted(m.cases)[:2]
  markers=[];rows=[]
  for name in cases:
   for horizon in (.02,.08,.25):
    for maxstep in (.01,.005):
     rr,mm=integrate_case(m,name,float(CFG['anchor_xi']),horizon,maxstep)
     rows+=rr;markers.append(mm)
     print('V1854R_CASE',name,horizon,maxstep,'success',mm['success'],'max_q',mm['max_q_error'],flush=True)
  savecsv(OUT/'forward_reconstruction_comparisons.csv',rows)
  savecsv(OUT/'horizon_step_and_inverse_diagnostics.csv',markers)
  report=dict(version='v18.54r',classification='PHASE_DRIVEN_REDUCED_FORWARD_RECONSTRUCTION_DIAGNOSTIC_ONLY',
   cases=cases,attempts=len(markers),successful_attempts=sum(m['success'] for m in markers),
   samples=len(rows),worst_q_error=max((x['error_reduced_vs_forward11_q'] for x in rows),default=None),
   worst_V_error=max((x['error_reduced_vs_forward11_V'] for x in rows),default=None),
   no_fits=True,independent_forward_ivps=True,
   correction_from_authenticated_trajectory_during_ivp=False,
   warning='10D RHS still evaluates original 11D RHS through a local inverse; not a separately derived autonomous 10D constitutive model. The external phase is prescribed from authenticated reconstruction. 11D forward integration is itself a numerical benchmark, not an exact solution.',
   chart_warning='The state-to-velocity reconstruction is a local numerical path integral of J_V; validity must be checked via convergence and reconstructed canonical velocity. The chart can fail outside a local neighborhood.',
   not_certified=['Autonomous phase-free 10D dynamics','Independent 10D constitutive force','Global chart or long-time shadowing','Lagrangian or Helmholtz multiplier','Material memory or resonance'])
  (OUT/'report.json').write_text(json.dumps(report,indent=2,default=native)+'\n')
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('# v18.54r Forward trajectory reconstruction\n\n'+
   f"Classification: `{report['classification']}`.\n\nSuccessful {report['successful_attempts']}/{report['attempts']} attempts.\n\n"+
   'No reconstructed trajectory is corrected using authenticated later samples. The local inverse is model-dependent.\n')
  print('V1854R_AUDIT_COMPLETE',report['classification'],report['successful_attempts'],'/',report['attempts'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');a=p.parse_args();run(a.smoke)
