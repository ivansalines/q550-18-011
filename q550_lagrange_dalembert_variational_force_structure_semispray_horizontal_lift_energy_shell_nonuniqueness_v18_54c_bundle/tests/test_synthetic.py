#!/usr/bin/env python3
"""Fast synthetic tests independent of archived nonlinear trajectory."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from variational_geometry import (physical,numerical_jac_v,numerical_cross_curl,
    semispray_lift,energy_shell_lift,symplectic_vertical_nullity)
p=dict(m_x=1.,gamma_rho=.3,gamma_x=.3,e_reserve=.01,barrier_B=.3,
       mu_x=.05,phi0=0.)
q=np.array([1.2,.4,-.8,.2,.52]);v=np.array([.08,-.11,.2,.03,.05]);k=.1667;phase=.25
r=physical(q,v,phase,k,p)
assert np.linalg.norm(numerical_jac_v(q,v,phase,k,p,1e-6)+r['damp'])<1e-9
assert abs(numerical_cross_curl(q,v,phase,k,p,1e-6)-r['coupling_curl'])<1e-9
assert abs(v@r['F']+r['grad_q']@v-r['work_no_phase'])<1e-12
assert r['dalembert_defect']<1e-12
assert np.linalg.eigvalsh(r['damp']).min()>-1e-12
s,rank=symplectic_vertical_nullity();assert s<1e-13 and rank==5
# Use the elementary phase-space coordinate chart W=identity here.
J=np.hstack([np.eye(5),np.zeros((5,6))]);D=np.hstack([np.zeros((5,5)),np.eye(5),np.zeros((5,1))]);E=np.zeros((1,11));E[0,10]=1.
Lspray=semispray_lift(J,D,E,-r['damp'])
assert np.linalg.norm(D@Lspray+.5*r['damp'])<1e-13
Le=energy_shell_lift(J,D,E,r['grad_q'],v)
assert np.linalg.norm(r['grad_q']@J@Le+v@D@Le)<1e-12
A=np.array([[0,-.2,.1,0,0],[.2,0,.3,.1,0],[-.1,-.3,0,0,.2],[0,-.1,0,0,.3],[0,0,-.2,-.3,0]])
Lp=energy_shell_lift(J,D,E,r['grad_q'],v,eta=.5,Gamma=A)
assert np.linalg.norm(r['grad_q']@J@Lp+v@D@Lp)<1e-12
assert np.linalg.norm(D@(Lp-Le))>1e-5
print('SYNTHETIC_VARIATIONAL_FORCE_SEMISPRAY_ENERGY_SHELL_PASS')
