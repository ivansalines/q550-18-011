#!/usr/bin/env python3
"""Clock gradient in xi and exact rank-one vertical-control diagnostics.
All external drive phases are held frozen during state variations.
"""
from __future__ import annotations
import numpy as np
E=np.zeros((1,11));E[0,10]=1.
def corrected_gradient(A,DV,V,s):
 A=np.asarray(A,float);DV=np.asarray(DV,float);V=np.asarray(V,float).reshape(5)
 if A.shape!=(11,11) or DV.shape!=(5,11):raise ValueError('GRADIENT_SHAPES')
 return float(s)*DV+np.outer(V,(E@A).ravel())
def adapted_lift(J,L0,beta):
 b=np.asarray(beta,float).reshape(1,5)
 if J.shape!=(5,11) or L0.shape!=(11,5):raise ValueError('LIFT_SHAPES')
 return L0-E.T@((E+b@J)@L0)
def audit_clock(A,J,DV,DQ,L0,N,beta):
 beta=np.asarray(beta,float).reshape(1,5)
 L=adapted_lift(J,L0,beta)
 cov=E+beta@J
 if np.linalg.norm(J@L-np.eye(5))>1e-8 or np.linalg.norm(cov@L)>1e-8 or np.linalg.norm(cov@N)>1e-8:
  raise RuntimeError('CLOCK_LIFT_CONSTRAINT')
 old_der=E@A+beta@DV
 new_der=E@A+beta@DQ
 old_source=(old_der@L).ravel();src=(new_der@L).ravel()
 g=(new_der@N).reshape(1,5);norm=float(np.linalg.norm(g));mag=float(np.linalg.norm(src))
 tol=max(1e-12,1e-10*float(np.linalg.norm(new_der)))
 rank=int(norm>tol)
 if rank:
  corr=-g.T@src.reshape(1,5)/float((g@g.T).item())
  res=float(np.linalg.norm(src+np.asarray(g@corr).ravel()))
  corrnorm=float(np.linalg.norm(corr))
 else:
  corr=np.zeros((5,5));res=mag;corrnorm=None
 # Exact push-forward of the state-clock change, including dot(J) in xi.
 R=np.eye(11);R[10,:]=cov.ravel();Rinv=np.linalg.inv(R)
 dotR=np.zeros((11,11));dotR[10,:]=np.asarray(beta@(DQ-J@A)).ravel()
 Ap=R@A@Rinv+dotR@Rinv
 covariance=float(np.linalg.norm(E@Ap@R@L-new_der@L)+np.linalg.norm(E@Ap@R@N-new_der@N))
 return dict(L=L,cov=cov,old_source=old_source,source=src,control=g,
   old_source_norm=float(np.linalg.norm(old_source)),source_norm=mag,
   control_norm=norm,rank=rank,minimum_correction_norm=corrnorm,
   cancellation_residual=res,maximum_covariance_defect=covariance)
def finite_vector_from_archived(row):
 return np.array([float(row['rate'+str(j)]) for j in range(1,6)])
def bounded_residual(source_norm,control_norm,cap):
 if cap<0:raise ValueError('NEGATIVE_CAP')
 return max(0.,source_norm-control_norm*cap)
def uniform_lower_bound(b0,epsilon,DQ_N_fro,DQ_L_fro):
 if epsilon<=0:raise ValueError('NONPOSITIVE_EPSILON')
 bottom=epsilon*DQ_N_fro
 top=max(0.,b0-epsilon*DQ_L_fro)
 return float('inf') if not bottom and top else (top/bottom if bottom else 0.)
