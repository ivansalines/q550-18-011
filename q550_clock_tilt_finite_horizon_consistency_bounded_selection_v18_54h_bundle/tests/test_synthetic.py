#!/usr/bin/env python3
"""Adversarial rank and finite-vector tests independent of Q550 parent archive."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from clock_tilt_h import bounded_residual,path_monotonic,finite_rate,limit_bound,tilt_geometry

def check():
 J=np.zeros((5,11));J[:5,:5]=np.eye(5)
 E=np.zeros((1,11));E[0,10]=1.
 N=np.zeros((11,5));N[5:10,:]=np.eye(5)
 L0=np.zeros((11,5));L0[:5,:]=np.eye(5)
 DV=np.zeros((5,11));DV[:,5:10]=np.eye(5)
 A=np.zeros((11,11));A[:5,5:10]=np.eye(5);A[10,4]=-3.4
 # a tilting-clock source from column q5, and vertical row control, rank one
 beta=np.array([0.01,0,0,0,0])
 passive=tilt_geometry(A,J,DV,L0,N,np.zeros(5))
 assert passive['rank']==0 and np.isclose(passive['source_norm'],3.4)
 mixed=tilt_geometry(A,J,DV,L0,N,beta)
 assert mixed['rank']==1 and np.isclose(mixed['min_correction_norm'],340.)
 assert abs(bounded_residual(3.4,.01,100)-2.4)<1e-12
 assert path_monotonic(2,np.array([1.,0,0,0,0]),beta)>0
 assert path_monotonic(.002,np.array([-1.,0,0,0,0]),beta)<0
 assert limit_bound(3.4,0.001,np.linalg.norm(DV@N),np.linalg.norm(DV@L0))>1000
 from scipy.linalg import expm
 h=.0001; phi=expm(h*A)
 vec,condition,right=finite_rate(phi,np.zeros(11),J,mixed['L'],beta,h)
 # finite rate has an exact h->0 source for linear constant-J and nilpotent A
 assert np.linalg.norm(vec-mixed['source'].ravel())<1e-9
 assert condition>0 and right<1e-12
 # A zero control cannot magically cancel nonzero source, regardless of K
 assert bounded_residual(3.4,0,1e20)==3.4
 print('SYNTHETIC_V1854H_CLOCK_TILT_RANK_MONOTONIC_BOUNDED_FINITE_PASS',flush=True)
if __name__=='__main__':check()
