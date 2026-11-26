#!/usr/bin/env python3
"""Clock tilt audit: exact local linear geometry and bounded control.

q5 is a model-defined configuration and theta'=omega/expit(z[8]) is strictly
positive on authenticated traces. State-mixed tau is a *new observable*, never
an automatic change of the physical clock.
"""
from __future__ import annotations
import numpy as np
from clock_rephasing_v1854g_frozen import E,setup

def tilt_geometry(A,J,DV,L0,N,beta,scale=1.):
 beta=np.asarray(beta,float).reshape(1,5)
 x=setup(A,J,DV,L0,beta,scale,N,atol=1e-13,rtol=1e-12)
 src=x['source'];g=x['control']
 gnorm=float(np.linalg.norm(g));snorm=float(np.linalg.norm(src))
 # The exact best residual under ||K||_F <= cap:
 # min ||src+gK|| = max(0, ||src||-||g||*cap).
 return dict(x,gradient_norm=gnorm,uncontrolled_source_norm=snorm)

def bounded_residual(source_norm,control_norm,cap):
 if cap<0 or source_norm<0 or control_norm<0:raise ValueError('INVALID_BOUNDED_CONTROL')
 return max(0.,float(source_norm)-float(control_norm)*float(cap))

def path_monotonic(theta_rate,q_rate,beta,scale=1.):
 theta_rate=float(theta_rate);q_rate=np.asarray(q_rate,float).reshape(5)
 beta=np.asarray(beta,float).reshape(5)
 return float(scale*theta_rate+beta@q_rate)

def finite_rate(phi,z1,J1,L0,beta,h,scale=1.):
 if h<=0:raise ValueError('NONPOSITIVE_HORIZON')
 cov1=scale*E+np.asarray(beta,float).reshape(1,5)@J1
 F=phi@L0;Q=J1@F
 sv=np.linalg.svd(Q,compute_uv=False)
 if sv[-1]<1e-10:raise RuntimeError('SINGULAR_PROJECTED_JACOBI')
 L1=np.linalg.solve(Q.T,F.T).T
 return np.asarray((cov1@L1/h)[0],float),float(sv[0]/sv[-1]),float(np.linalg.norm(J1@L1-np.eye(5)))

def limit_bound(b0,epsilon,dvn_norm,perturb_source_norm,scale=1.):
 """Lower bound on any exact cancelling vertical correction K, for ||beta||=eps.
 ||source|| >= a||b0||-eps*||DV L||, ||control|| <= eps*||DV N||.
 """
 if epsilon<=0:raise ValueError('POSITIVE_EPSILON_REQUIRED')
 numerator=max(0.,scale*float(b0)-epsilon*float(perturb_source_norm))
 denominator=epsilon*float(dvn_norm)
 return float('inf') if denominator==0 and numerator>0 else (numerator/denominator if denominator else 0.)
