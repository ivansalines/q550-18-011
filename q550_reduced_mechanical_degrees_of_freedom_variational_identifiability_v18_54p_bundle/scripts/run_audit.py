#!/usr/bin/env python3
"""v18.54p: Reduced mechanical DOF and variational identifiability.

Use authenticated first-order model and exact q,V Jacobians. A rank-10
submersion (q,V) can describe five second-order configuration variables
locally, but does not imply existence/uniqueness of kinetic Lagrangian.

A frozen-forcing, off-orbit vertical test assesses whether projected acceleration
is locally projectable to (q,V) at fixed phase/drive parameters. The derivative
of forcing phase along an actual orbit is NOT included: this is explicitly a
necessary conditional obstruction test, not a full closure certificate.
"""
import argparse,csv,json,math
from contextlib import ExitStack
import numpy as np
from scipy.linalg import null_space
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from geometry_i_verified import E
OUT=ROOT/'results'

def rank_singular(B):
 sv=np.linalg.svd(B,compute_uv=False)
 tol=max(B.shape)*np.finfo(float).eps*max(float(sv[0]),1.)*100
 return int(np.sum(sv>tol)),sv

def csvwrite(path,rows):
 if not rows:return
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def scalar(x):
 if isinstance(x,(np.bool_,np.integer,np.floating)):return x.item()
 raise TypeError(type(x).__name__)

def accel(m,name,z,phase,omega,kappa):
 # xi parameter from authenticated RHS; for V=dq/dtheta, derivative
 # with respect to xi is (dV/dz) rhs at frozen external forcing phase.
 # The full xi-dependent forcing derivative is outside this test.
 rhs=m.tangent.rhs_material_xi(z,phase,omega,kappa,m.params,m.torque)
 Bv=m.tangent.physical_velocity_jacobian(z,m.mx)
 s=float(rhs[10]);
 if abs(s)<1e-10:raise RuntimeError('CLOCK_RATE_SINGULAR')
 return Bv@rhs/s

def run(smoke=False):
 with ExitStack() as stack:
  p=load_parent(stack,light=smoke)
  if smoke:
   # distinct rank-nullity regression on a controlled 11->10 map
   H=np.c_[np.eye(10),np.zeros((10,1))]
   r,sv=rank_singular(H)
   assert r==10 and null_space(H).shape==(11,1)
   print('V1854P_PREFLIGHT_PASS parent_authenticated_rank_nullity_10_plus_1',flush=True)
   return
  m=PhysicalData(p,CFG['xi_start'],CFG['xi_end'])
  OUT.mkdir(exist_ok=True)
  rows=[];markers=[];samples=[float(CFG['anchor_xi']),21.991,22.150,22.337]
  steps=(3e-4,1e-4,3e-5)
  for name in sorted(m.cases):
   case=m.cases[name]
   for xi in samples:
    st=m.get(name,xi)
    J=st['J'];Bv=m.tangent.physical_velocity_jacobian(st['z'],m.mx)
    B=np.vstack([J,Bv]); C=np.vstack([B,E])
    rq,sq=rank_singular(J);rv,sv=rank_singular(Bv)
    r10,s10=rank_singular(B);r11,s11=rank_singular(C)
    # Existence of 5D coordinate q and 5D velocity V is a local chart
    # question only; E is a distinguished clock, not mechanical DOF.
    N=null_space(B, rcond=1e-11)
    clock_cross=float(np.linalg.norm(E@N)) if N.size else 0.
    phase=float(case['phase'](xi));omega=case['omega'];kappa=case['kappa']
    base=accel(m,name,st['z'],phase,omega,kappa)
    # finite difference of projected acceleration in directions that leave
    # q,V unchanged to first order; never alter the physical trace or refit.
    for j in range(N.shape[1]):
     direction=N[:,j]
     for h in steps:
      ap=accel(m,name,st['z']+h*direction,phase,omega,kappa)
      am=accel(m,name,st['z']-h*direction,phase,omega,kappa)
      deriv=(ap-am)/(2*h)
      # effect on q and V scales as h^2; report measured first order
      qplus=m.tangent.config_jacobian(st['z'],m.mx)@direction
      vplus=Bv@direction
      rows.append(dict(case=name,xi=xi,null_direction=j,h=h,rank_q=rq,rank_V=rv,rank_qV=r10,rank_qVE=r11,
       qV_min_singular=float(s10[-1]),qVE_min_singular=float(s11[-1]),
       clock_null_overlap=clock_cross,vertical_q_derivative=float(np.linalg.norm(qplus)),
       vertical_V_derivative=float(np.linalg.norm(vplus)),
       vertical_acceleration_derivative=float(np.linalg.norm(deriv)),
       relative_vertical_acceleration_derivative=float(np.linalg.norm(deriv)/max(np.linalg.norm(base),1e-12)),
       projected_acceleration_norm=float(np.linalg.norm(base)),
       test_kind='FROZEN_PHASE_OFF_ORBIT_DIAGNOSTIC'))
    markers.append(dict(case=name,xi=xi,rank_q=rq,rank_V=rv,rank_qV=r10,rank_qVE=r11,
      qV_nullity=11-r10,qVE_nullity=11-r11,
      clock_null_overlap=clock_cross,second_order_kinematic_defect=float(np.linalg.norm(st['J']@st['rhs']/st['s']-st['u']/st['s'])),
      projected_acceleration_norm=float(np.linalg.norm(base))))
  csvwrite(OUT/'reduced_state_submersion_and_projectability.csv',rows)
  csvwrite(OUT/'reduced_state_rank_markers.csv',markers)
  ranks=sorted(set(x['rank_qV'] for x in markers))
  ext_ranks=sorted(set(x['rank_qVE'] for x in markers))
  max_vertical=max((x['relative_vertical_acceleration_derivative'] for x in rows),default=None)
  # No EL multiplier is inferred from finite rank or projectability.
  result={
    'version':'v18.54p', 'classification':'REDUCED_MECHANICAL_VARIATIONAL_IDENTIFIABILITY_DIAGNOSTIC_ONLY',
    'physical_cases':len(m.cases),'marker_count':len(markers),'directional_rows':len(rows),
    'rank_qV_values':ranks,'rank_qV_clock_values':ext_ranks,
    'max_relative_frozen_phase_vertical_acceleration_derivative':max_vertical,
    'reduced_second_order_candidate_dimension_if_rank10':5 if ranks==[10] else None,
    'interpretation':'A rank-10 (q,V) map permits a local five-configuration-variable phase-space chart. This does not prove that dynamics descends to that chart, that a nondegenerate Lagrangian exists, or that the clock is mechanical.',
    'frozen_phase_limit':'Off-orbit derivatives freeze external forcing phase and omega. Nonautonomous xi phase derivatives are excluded; any vanishing vertical defect is necessary but not sufficient for full time-dependent descent.',
    'variational_inverse_problem':'A reduced Euler-Lagrange multiplier must satisfy Helmholtz conditions and reproduce the authenticated dynamics including forcing, dissipation, constraints and explicit clock dependence; not reconstructed here.',
    'not_certified':['No nondegenerate reduced kinetic Hessian','No 11D kinetic mass tensor','No Euler-Lagrange or Lagrange-dAlembert reconstruction','No physical memory or resonance mechanism','No gauge-invariant reduction from a pointwise rank test'],
    'new_fits':False,'new_ivps':False,'model_source':'authenticated Q550 RHS, config and physical-velocity Jacobians',
    'finite_difference_steps':list(steps)
  }
  (OUT/'report.json').write_text(json.dumps(result,indent=2,default=scalar)+'\n')
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('# v18.54p — Reduced Mechanical Degrees of Freedom & Variational Identifiability\n\n'
   'Classification: **REDUCED_MECHANICAL_VARIATIONAL_IDENTIFIABILITY_DIAGNOSTIC_ONLY**.\n\n'
   f"(q,V) rank values: {ranks}; (q,V,clock) rank values: {ext_ranks}.\n\n"
   f"Maximum frozen-phase vertical acceleration derivative ratio: {max_vertical}.\n\n"
   'The vertical off-orbit test is conditional on frozen forcing phase and does not establish complete projectability. '
   'Even full rank and an apparent five-coordinate second-order chart do not prove variationality or a constitutive mass tensor.\n')
  print('V1854P_AUDIT_COMPLETE',result['classification'],'qV_rank',ranks,'qVE_rank',ext_ranks,
        'vertical_max',max_vertical,flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');a=parser.parse_args();run(a.smoke)
