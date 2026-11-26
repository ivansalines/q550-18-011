#!/usr/bin/env python3
"""Exact algebraic and coordinate-frame tests, no physical Q550 IVP."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from lift_geometry import kinetic_sasaki,family_lift,frame_data,metric_cost,b0,gauge_algebra_check,connection_tilt_lift
class Stub:
 @staticmethod
 def config_jacobian(z,mx):return np.c_[np.eye(5),np.zeros((5,6))]
 @staticmethod
 def physical_velocity_jacobian(z,mx):return np.c_[np.zeros((5,5)),np.eye(5),np.zeros((5,1))]
 @classmethod
 def tangent_lift(cls,z,mx,mode):
  R=np.r_[np.eye(5),np.zeros((6,5))]
  if mode=='fixed_generalized_velocity':R[5:10]=np.diag([1,2,3,4,5])*.1
  return R
z=np.zeros(11);z[8]=0.25;v=np.array([.3,.2,.8,-.4,.1]);r=Stub()
L,M,K,W=kinetic_sasaki(z,1,r)
assert np.linalg.norm(r.config_jacobian(z,1)@L-np.eye(5))<1e-13
assert np.linalg.norm(r.physical_velocity_jacobian(z,1)@L)<1e-13
assert np.linalg.norm(L.T@M@K)<1e-13
Lgen=family_lift(z,1,r,1.)
assert metric_cost(L,M)<metric_cost(Lgen,M)
Bg=b0(z,.7,1,r,Lgen,v)
for a in [0,.1,.5,1.]:
 l=family_lift(z,1,r,a)
 assert np.linalg.norm(b0(z,.7,1,r,l,v)-a*Bg)<1e-14
assert np.linalg.eigvalsh(M).min()>0
G=np.zeros((5,5));G[0,1]=1.;G[1,0]=-1.
Lt=connection_tilt_lift(z,1,r,G,.5)
assert np.linalg.norm(r.physical_velocity_jacobian(z,1)@Lt+.5*G)<1e-14
assert max(gauge_algebra_check(z,1,r,Lgen,Bg).values())<1e-12
print('SYNTHETIC_KINETIC_HORIZONTAL_AND_GAUGE_PASS',flush=True)
