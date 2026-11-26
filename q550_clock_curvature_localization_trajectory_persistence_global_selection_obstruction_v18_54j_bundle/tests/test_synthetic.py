#!/usr/bin/env python3
"""Adversarial exact-vs-FD Hessian tests and synthetic off-anchor persistence."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from clock_curvature_i import symmetric_hessian_to_cancel,gaussian_curvature_bump
from clock_j import sum_clock

def main():
 u=np.array([1.,-.3,.7,.2,.1]);base=np.array([2.,-1.,.2,.3,-.5])
 H=symmetric_hessian_to_cancel(u,base)
 if np.linalg.norm(H@u+base)>1e-12:raise AssertionError('CURVATURE_ANCHOR_FAIL')
 center=np.zeros(5);w=.04
 f,a,HH=gaussian_curvature_bump(center,center,H,w)
 if max(abs(f),np.linalg.norm(a),np.linalg.norm(HH-H))>1e-12:raise AssertionError('CURVATURE_CENTRE_FAIL')
 x=w*np.array([.3,-.4,.1,.2,-.1]);h=1e-6
 f,a,HH=gaussian_curvature_bump(x,center,H,w)
 gnum=np.zeros(5);Hnum=np.zeros((5,5))
 for k in range(5):
  e=np.eye(5)[k];fp,ap,_=gaussian_curvature_bump(x+h*e,center,H,w);fm,am,_=gaussian_curvature_bump(x-h*e,center,H,w)
  gnum[k]=(fp-fm)/(2*h);Hnum[:,k]=(ap-am)/(2*h)
 if np.linalg.norm(a-gnum)>2e-8 or np.linalg.norm(HH-Hnum)>2e-6:raise AssertionError('BUMP_FD_FAIL')
 centers=[{'q':np.zeros(5),'H':H},{'q':np.ones(5)*.02,'H':.2*H}]
 ss=sum_clock(x,centers,w)
 bb=[gaussian_curvature_bump(x,c['q'],c['H'],w) for c in centers]
 if not (abs(ss[0]-sum(y[0] for y in bb))<1e-12 and np.linalg.norm(ss[1]-sum((y[1] for y in bb),np.zeros(5)))<1e-12):raise AssertionError('SUM_CLOCK_FAIL')
 print('SYNTHETIC_CURVATURE_HESSIAN_STITCH_AND_FD_PASS',flush=True)
if __name__=='__main__':main()
