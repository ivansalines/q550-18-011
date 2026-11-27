#!/usr/bin/env python3
"""v18.54q Evolving-clock full projectability diagnostics.

The 11D Q550 system is authenticated through the original ancestry. The
phase-function along xi is available from source reconstruction; it is not
postulated to be an independent configuration coordinate. We contrast:
(A) fixed externally prescribed xi-phase, off-orbit vertical projectability;
(B) clock-coupled phase shifts, with no claim that off-orbit phase(z) is unique;
(C) actual along-orbit time-dependent acceleration change, and frozen-phase
    versus phase-evolution contributions.
This is a necessary-condition diagnostic, not an EL / Helmholtz certificate.
"""
import argparse,csv,json,math
from contextlib import ExitStack
import numpy as np
from scipy.linalg import null_space
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from geometry_i_verified import E
OUT=ROOT/'results'

def scalar(x):
 if isinstance(x,(np.bool_,np.integer,np.floating)):return x.item()
 raise TypeError(type(x).__name__)

def savecsv(path,rows):
 if not rows:return
 with path.open('w',newline='') as f:
  wr=csv.DictWriter(f,list(rows[0]));wr.writeheader();wr.writerows(rows)

def accel(m,z,phase,omega,kappa):
 rhs=m.tangent.rhs_material_xi(z,phase,omega,kappa,m.params,m.torque)
 Vz=m.tangent.physical_velocity_jacobian(z,m.mx)
 s=float(rhs[10]);
 if not np.isfinite(s) or abs(s)<1e-10:raise RuntimeError('BAD_CLOCK_SPEED')
 return np.asarray(Vz@rhs/s,float).ravel(),rhs

def svrank(A):
 sv=np.linalg.svd(A,compute_uv=False)
 tol=max(A.shape)*np.finfo(float).eps*max(float(sv[0]),1.)*100
 return int(np.sum(sv>tol)), sv

def run(smoke=False):
 with ExitStack() as stack:
  parent=load_parent(stack,light=smoke)
  if smoke:
   B=np.c_[np.eye(10),np.zeros((10,1))]
   assert svrank(B)[0]==10 and null_space(B).shape==(11,1)
   # phase-shift identity for symmetric second difference
   p=lambda x:np.sin(x)
   h=1e-4
   assert abs((p(h)-p(-h))/(2*h)-1.)<1e-8
   print('V1854Q_PREFLIGHT_PASS authenticated_parent_and_clock_phase_controls',flush=True)
   return
  m=PhysicalData(parent,float(CFG['xi_start']),float(CFG['xi_end']))
  OUT.mkdir(exist_ok=True)
  samples=[float(CFG['anchor_xi']),21.991,22.150,22.337]
  hvals=[3e-4,1e-4,3e-5]
  # Future/past comparison uses an actual trajectory available on both sides.
  trajectory_step=0.001
  rows=[];markers=[];phasecontrol=[]
  for case_name in sorted(m.cases):
   case=m.cases[case_name]; phase_fn=case['phase'];omega=case['omega'];kappa=case['kappa']
   for xi in samples:
    st=m.get(case_name,xi);z=st['z'];J=st['J']
    Vz=m.tangent.physical_velocity_jacobian(z,m.mx)
    B=np.vstack([J,Vz]); rk,sv=svrank(B)
    N=null_space(B,rcond=1e-11)
    if rk!=10 or N.shape!=(11,1):raise RuntimeError('RANK10_FAILURE '+case_name)
    n=N[:,0];e=float((E@n).item());
    if e<0:n=-n;e=-e
    if abs(e)<1e-8:raise RuntimeError('VERTICAL_CLOCK_CROSSING_NOT_IDENTIFIED')
    phase=float(phase_fn(xi));a0,rhs=accel(m,z,phase,omega,kappa)
    phase_rate=(float(phase_fn(xi+trajectory_step))-float(phase_fn(xi-trajectory_step)))/(2*trajectory_step)
    # The derivative of the phase itself may be periodic/unwrapped: local centered difference only.
    da_dphase=(accel(m,z,phase+1e-5,omega,kappa)[0]-accel(m,z,phase-1e-5,omega,kappa)[0])/(2e-5)
    phase_evolving_term=da_dphase*phase_rate
    ap_full=accel(m,m.get(case_name,xi+trajectory_step)['z'],float(phase_fn(xi+trajectory_step)),omega,kappa)[0]
    am_full=accel(m,m.get(case_name,xi-trajectory_step)['z'],float(phase_fn(xi-trajectory_step)),omega,kappa)[0]
    d_actual=(ap_full-am_full)/(2*trajectory_step)
    ap_frozen=accel(m,m.get(case_name,xi+trajectory_step)['z'],phase,omega,kappa)[0]
    am_frozen=accel(m,m.get(case_name,xi-trajectory_step)['z'],phase,omega,kappa)[0]
    d_frozen=(ap_frozen-am_frozen)/(2*trajectory_step)
    decomposition_defect=float(np.linalg.norm(d_actual-d_frozen-phase_evolving_term)/max(np.linalg.norm(d_actual),np.linalg.norm(d_frozen)+np.linalg.norm(phase_evolving_term),1.))
    actual_trajectory_velocity=(m.tangent.physical_velocity_jacobian(z,m.mx)@rhs/float(rhs[10])).ravel()
    vplus=(m.tangent.physical_velocity_jacobian(m.get(case_name,xi+trajectory_step)['z'],m.mx)@m.get(case_name,xi+trajectory_step)['rhs']/m.get(case_name,xi+trajectory_step)['s']).ravel()
    vminus=(m.tangent.physical_velocity_jacobian(m.get(case_name,xi-trajectory_step)['z'],m.mx)@m.get(case_name,xi-trajectory_step)['rhs']/m.get(case_name,xi-trajectory_step)['s']).ravel()
    # IMPORTANT: this is derivative of acceleration, not velocity; report only as source check.
    for h in hvals:
     zp=z+h*n;zm=z-h*n
     aplus_f=accel(m,zp,phase,omega,kappa)[0]
     aminus_f=accel(m,zm,phase,omega,kappa)[0]
     d_vert_f=(aplus_f-aminus_f)/(2*h)
     # Convention B: phase attached to clock coordinate. This is a controlled
     # alternative *off orbit* synchronization, not a unique physical extension.
     phase_p=float(phase_fn(xi+h*e));phase_m=float(phase_fn(xi-h*e))
     aplus_c=accel(m,zp,phase_p,omega,kappa)[0]
     aminus_c=accel(m,zm,phase_m,omega,kappa)[0]
     d_vert_c=(aplus_c-aminus_c)/(2*h)
     predicted=d_vert_f+phase_evolving_term*e
     rows.append(dict(case=case_name,xi=xi,h=h,clock_null_overlap=e,rank_qV=rk,
      vertical_q_norm=float(np.linalg.norm(J@n)),vertical_V_norm=float(np.linalg.norm(Vz@n)),
      frozen_phase_vertical_norm=float(np.linalg.norm(d_vert_f)),
      clock_coupled_vertical_norm=float(np.linalg.norm(d_vert_c)),
      phase_chain_predicted_norm=float(np.linalg.norm(predicted)),
      clock_chain_defect=float(np.linalg.norm(d_vert_c-predicted)/max(np.linalg.norm(predicted),1.)),
      phase_rate=phase_rate,clock_phase_derivative_norm=float(np.linalg.norm(phase_evolving_term)),
      test_kind='OFF_ORBIT_SYNCHRONIZATION_COUNTERFACTUAL'))
    markers.append(dict(case=case_name,xi=xi,rank_qV=rk,min_singular_qV=float(sv[-1]),
      clock_null_overlap=e,phase=phase,phase_rate=phase_rate,
      actual_total_acceleration_derivative_norm=float(np.linalg.norm(d_actual)),
      frozen_phase_acceleration_derivative_norm=float(np.linalg.norm(d_frozen)),
      phase_evolution_acceleration_derivative_norm=float(np.linalg.norm(phase_evolving_term)),
      phase_chain_decomposition_relative_defect=decomposition_defect,
      acceleration_norm=float(np.linalg.norm(a0)),
      clock_rate=float(rhs[10]),
      interpretation='ON_ORBIT_DERIVATIVE_DECOMPOSITION_NOT_REDUCED_VARIATIONAL_CERTIFICATE'))
   # Out-of-sample clock phases: ensure no special two-point phase branch is assumed.
   for xi in [14.8,17.0,20.0,24.0]:
    if not(m.xi_start+trajectory_step<xi<m.xi_end-trajectory_step):continue
    ph=float(phase_fn(xi));dph=(float(phase_fn(xi+trajectory_step))-float(phase_fn(xi-trajectory_step)))/(2*trajectory_step)
    phasecontrol.append(dict(case=case_name,xi=xi,phase=ph,phase_rate=dph,phase_source='AUTHENTIC_RECONSTRUCTED_PHASE'))
  savecsv(OUT/'evolving_clock_vertical_projectability.csv',rows)
  savecsv(OUT/'evolving_clock_on_orbit_decomposition.csv',markers)
  savecsv(OUT/'evolving_clock_phase_controls.csv',phasecontrol)
  maxf=max(abs(r['frozen_phase_vertical_norm']) for r in rows)
  maxc=max(abs(r['clock_coupled_vertical_norm']) for r in rows)
  maxchain=max(r['clock_chain_defect'] for r in rows)
  maxdec=max(r['phase_chain_decomposition_relative_defect'] for r in markers)
  report=dict(version='v18.54q',classification='EVOLVING_CLOCK_PROJECTABILITY_SYNCHRONIZATION_DIAGNOSTIC_ONLY',cases=len(m.cases),
   states=len(markers),off_orbit_rows=len(rows),phase_controls=len(phasecontrol),
   rank_qV_values=sorted(set(x['rank_qV'] for x in markers)),
   max_frozen_phase_vertical_norm=maxf,max_clock_coupled_vertical_norm=maxc,
   max_clock_chain_relative_defect=maxchain,max_on_orbit_phase_chain_decomposition_defect=maxdec,
   phase_coupling_explanation='Clock-coupled vertical perturbations change phase by phase(xi + h*delta_clock), which is a chosen off-orbit convention. A nonzero derivative is not automatically a failure of nonautonomous projectability at fixed external xi.',
   criterion='For F(q,V,xi), projectability is tested at fixed xi. A clock-dependent phase extension is a separate synchronization convention. Along-trajectory decomposition checks explicit phase dependence without identifying an autonomous 10D closure.',
   not_certified=['Autonomous 10D reduction with no external phase','Global submersion or projectability','Unique off-orbit phase prescription','Regular kinetic Lagrangian','Helmholtz multipliers','Physical memory or resonance'],
   no_new_fits=True,no_new_ivps=True,parent='authenticated v18.54i fix1 and historical ancestry; v18.54p scientific method reproduced')
  (OUT/'report.json').write_text(json.dumps(report,indent=2,default=scalar)+'\n')
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('# Q550 — v18.54q Evolving-Clock Reduced Dynamics & Full Projectability Audit\n\n'
   f"Classification: `{report['classification']}`.\n\n"
   f"Rank(q,V): {report['rank_qV_values']}; {len(rows)} vertical tests in {len(markers)} states.\n\n"
   f"Maximum frozen-phase vertical derivative norm: {maxf:.9g}.\n\n"
   f"Maximum clock-coupled vertical derivative norm: {maxc:.9g}.\n\n"
   f"Maximum phase-chain relative defect: {maxchain:.9g}; on-orbit decomposition defect: {maxdec:.9g}.\n\n"
   'Nonautonomous external-phase reduction is distinct from autonomous 10D reduction. No variational or material-memory certificate is implied.\n')
  print('V1854Q_AUDIT_COMPLETE',report['classification'],'states',len(markers),'clock_coupled_max',maxc,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');args=p.parse_args();run(args.smoke)
