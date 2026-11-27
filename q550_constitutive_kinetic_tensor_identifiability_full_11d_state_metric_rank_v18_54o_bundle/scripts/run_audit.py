#!/usr/bin/env python3
"""v18.54o: 11D state metric identifiability vs constitutive kinetic mass audit.

NO invented 11D constitutive mass tensor. In a first-order 11D evolution,
(q,V,theta) is a state-observation map, not 11 configuration coordinates.
D_V.T D_V has rank <= 5; a positive state Gram may be obtained by adding
position and clock components, explicitly labeled NOT kinetic constitutive.
All comparisons use authenticated trajectories and model differential maps.
"""
from pathlib import Path
from contextlib import ExitStack
import argparse,csv,json
import numpy as np
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from parent_m import freeze,evaluated
OUT=ROOT/'results'
SCALES=[.25,.5,1.,2.,4.]

def spectrum(B):
    sv=np.linalg.svd(B,compute_uv=False)
    tol=max(B.shape)*np.finfo(float).eps*max(sv[0],1.)*100.
    rank=int(np.sum(sv>tol))
    return rank,sv,float(sv[-1]/sv[0]) if sv[0] else 0.

def putcsv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def measure(st,beta):
    J=st['J']
    # tangent.physical_velocity_jacobian is d(V=dq/dxi_clock)/dz.
    # The ancestral clock is xi and its actual differential is E.
    from geometry_i_verified import E
    DV=st['DQ'] # d(u=dq/dxi)/dz, already assembled in trajectory_j
    # Retrieve the independently defined, actual physical velocity derivative.
    # This is the observable jacobian supplied by the authenticated model.
    global model
    Bv=model.tangent.physical_velocity_jacobian(st['z'],model.mx)
    qrank,qs,qratio=spectrum(J)
    vrank,vs,vratio=spectrum(Bv)
    O=np.vstack([J,beta*Bv,E]);rank,ss,ratio=spectrum(O)
    # Not a mechanical kinetic metric! This is the Gram of the state observation.
    G=O.T@O
    err=float(np.linalg.norm(G-(J.T@J+beta**2*Bv.T@Bv+E.T@E)))/max(np.linalg.norm(G),1e-30)
    return dict(kinetic_velocity_rank=vrank,config_rank=qrank,state_rank=rank,
                state_min_singular=float(ss[-1]),state_max_singular=float(ss[0]),
                state_condition=float(ss[0]/ss[-1]) if ss[-1]>0 else float('inf'),
                state_gram_min_eigenvalue=float(np.linalg.eigvalsh(G)[0]),
                gram_identity_defect=err,kinetic_nullity_at_least=11-vrank,
                beta=beta)

def run(smoke=False):
 global model
 with ExitStack() as stack:
    parent=load_parent(stack,light=smoke)
    if smoke:
      # preflight must not claim any constitutive 11D metric
      print('V1854O_PREFLIGHT_PASS authenticated_source_and_parent',flush=True);return
    model=PhysicalData(parent,CFG['xi_start'],CFG['xi_end'])
    anchor=model.get(CFG['anchor_case'],float(CFG['anchor_xi']))
    centers,weights=freeze(model)
    rows=[]
    anchors=[]
    for key in model.cases:
      for xi in [float(CFG['anchor_xi']),21.991,22.150,22.337]:
        st=model.get(key,xi)
        ev=evaluated(st,centers,weights)
        for beta in SCALES:
          m=measure(st,beta)
          rows.append(dict(case=key,xi=xi,ratio=ev['ratio'],**m))
    OUT.mkdir(exist_ok=True)
    putcsv('eleven_dimensional_state_observation_rank.csv',rows)
    # Full-rank of an observation map must never be misread as constitutive mass.
    rv=[r for r in rows if abs(r['beta']-1)<1e-9]
    K_ranks=sorted(set(r['kinetic_velocity_rank'] for r in rows))
    O_ranks=sorted(set(r['state_rank'] for r in rows))
    valid_gram=max(r['gram_identity_defect'] for r in rows)<1e-12
    spd=all(r['state_rank']==11 and r['state_gram_min_eigenvalue']>0 for r in rows)
    report=dict(version='v18.54o',classification='KINETIC_CONSTITUTIVE_11D_NOT_IDENTIFIED',
     objective='Distinguish dynamically grounded observable Jacobians from a constitutive mechanical kinetic metric',
     kinetic_velocity_rank_values=K_ranks,observation_state_rank_values=O_ranks,
     state_observation_gram_spd_on_tested_nodes=spd,algebraic_gram_identity_pass=valid_gram,
     physical_cases=len(model.cases),samples=len(rows),no_new_ivps=True,no_new_clock_fit=True,
     velocity_kinetic_candidate='dV/dz.T @ dV/dz (rank at most 5, not SPD in 11D)',
     state_observation_candidate='J_q.T J_q + beta^2 J_V.T J_V + E.T E',
     state_observation_caveat='If SPD, it is a scale-dependent state-observation Gram, not the constitutive Hessian d2T/dqdot2',
     structural_obstruction='An 11D first-order vector field and the output map do not uniquely identify an 11-coordinate second-order kinetic Lagrangian; xi clock is not an independent mechanical configuration coordinate',
     requirements_for_constitutive_certificate=['Provide explicit T(q,qdot,parameters) or L(q,qdot) for complete mechanical independent configuration degrees of freedom','Identify constraints and phase or clock gauge before evaluating Hessian','Verify Legendre rank and signature on physical constraint manifold','Derive/validate equations from Euler-Lagrange or constrained Lagrange-dAlembert and check against authenticated RHS','Only then compute connection and transport, without arbitrary nullspace completion'],
     not_certified=['No nondegenerate mechanical 11D kinetic mass','No unique physical Levi-Civita connection','No material memory or autoresonance or remote cancellation mechanism'])
    (OUT/'report.json').write_text(json.dumps(report,indent=2,default=lambda x: x.item() if hasattr(x,'item') else str(x))+'\n')
    (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text("""# v18.54o — Constitutive Kinetic Tensor Identifiability & Full-11D State-Metric Rank Audit

**Decision: KINETIC_CONSTITUTIVE_11D_NOT_IDENTIFIED**.

The actual trajectory Jacobians J_q and J_V have been extracted from the authenticated 11D model.
The velocity kinetic candidate J_V^T J_V is necessarily rank <=5 in 11D.
The observation Gram J_q^T J_q + beta^2 J_V^T J_V + E^T E is separately audited for full rank and scale sensitivity.
Even when positive definite, that observation Gram is **not** the constitutive kinetic mass tensor.
A full first-order model does not by itself supply a unique kinetic Lagrangian, and the clock coordinate must not be treated as an invented mechanical degree of freedom.

- Cases: {cases}; state points x beta: {samples}
- Velocity-map ranks: {kr}; state-observation ranks: {oranks}
- State observation SPD on sampled points: {spd}
- No new IVPs or fitting; no physical 11D kinetic certificate.
""".format(cases=len(model.cases),samples=len(rows),kr=K_ranks,oranks=O_ranks,spd=spd))
    print('V1854O_AUDIT_COMPLETE',report['classification'],'kinetic_rank',K_ranks,'state_rank',O_ranks,'observation_SPD',spd,flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');a=p.parse_args();run(a.smoke)
