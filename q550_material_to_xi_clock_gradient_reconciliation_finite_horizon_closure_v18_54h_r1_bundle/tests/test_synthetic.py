#!/usr/bin/env python3
"""Adversarial analytic tests for the xi time change and finite-rate limit."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from clock_gradient_r1 import corrected_gradient,audit_clock,bounded_residual,uniform_lower_bound,E

def check():
 # Five configurations, five velocities, one passive clock.
 J=np.zeros((5,11));J[:,:5]=np.eye(5)
 L0=np.zeros((11,5));L0[:5]=np.eye(5)
 N=np.zeros((11,5));N[5:10,:]=np.eye(5)
 A=np.zeros((11,11));A[:5,5:10]=np.eye(5)
 A[10,4]=-3.4
 DV=np.zeros((5,11));DV[:,5:10]=np.eye(5)
 s=1.7;V=np.array([0.8,-0.4,0.1,0.2,0.07])
 DQ=corrected_gradient(A,DV,V,s)
 assert np.linalg.norm(DQ-(s*DV+np.outer(V,A[10])))<1e-15
 for beta in ([0]*5,[0.01,0,0,0,0],[0,0,0,0,0.01]):
  w=audit_clock(A,J,DV,DQ,L0,N,beta)
  assert w['maximum_covariance_defect']<1e-12
  assert (w['rank']==0 if not np.linalg.norm(beta) else w['rank']==1)
  if np.linalg.norm(beta):
   assert w['cancellation_residual']<1e-12
   assert w['minimum_correction_norm']>0
   assert bounded_residual(w['source_norm'],w['control_norm'],0)==w['source_norm']
 # Correct xi Jacobian versus material DV: finite xi flow tangent is DQ, not DV.
 eps=1e-5
 for j in range(11):
  u=np.zeros(11);u[j]=eps
  def synthetic_qprime(delta):
   # s is state-varying with ds = EA, and V is state-varying with dV=DV.
   return (s+A[10]@delta)*(V+DV@delta)
  numerical=(synthetic_qprime(u)-synthetic_qprime(-u))/(2*eps)
  assert np.linalg.norm(numerical-DQ[:,j])<1e-10
 assert uniform_lower_bound(3.4,0.01,2.5,0.2)>100
 print('SYNTHETIC_MATERIAL_TO_XI_GRADIENT_RANK_COVARIANCE_PASS',flush=True)
if __name__=='__main__':check()
