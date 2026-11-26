#!/usr/bin/env python3
"""End-to-end algebraic unit checks, including nonsingular non-orthogonal gauge."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from window_geometry import E,ECLOCK,weighted_frame,finite_candidate,gauge_covariance,pareto_mask,get_candidates
rng=np.random.default_rng(1854)
J=np.zeros((5,11));J[:,:5]=np.eye(5)
D=np.zeros((5,11));D[:,5:10]=np.eye(5)
B=np.vstack((J,D,E))
L0=np.zeros((11,5));L0[:5]=np.eye(5)
L1=L0.copy();L1[5:10]=.2*np.eye(5)
Phi=np.eye(11);Phi[5:10,:5]=.07*np.eye(5);Phi[10,:5]=.01
h=.07
r=finite_candidate(Phi,J,B,L0,L1,h)
assert r['corrected_passive_error']<1e-14
assert r['corrected_lift_constraint']<1e-14
assert r['clock_rate']>0
assert r['jacobi_rate']>0
assert r['corrected_distance']>0
err,err_norm=gauge_covariance(Phi,J,L0,L1,B)
assert err<1e-13 and err_norm<1e-13
z=finite_candidate(Phi,J,B,L0,L1,h,(2,.5))
assert abs(z['clock_rate']-r['clock_rate'])<1e-13
assert z['jacobi_rate']!=r['jacobi_rate']
cs=get_candidates({'a':L0,'b':L1},{'a':L0,'b':L1},[-1,0,1],[['a','b']])
assert len(cs)==5
for a,b in cs.values():assert np.linalg.norm(J@a-np.eye(5))<1e-13
points=[{'jacobi_rate':1,'clock_rate':3},{'jacobi_rate':2,'clock_rate':2},
        {'jacobi_rate':3,'clock_rate':1},{'jacobi_rate':4,'clock_rate':4}]
assert pareto_mask(points).tolist()==[True,True,True,False]
print('SYNTHETIC_PHYSICAL_FRAME_JACOBI_CLOCK_GAUGE_PARETO_PASS',flush=True)
