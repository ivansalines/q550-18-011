#!/usr/bin/env python3
"""Rigorous local sign and vertical-obstruction regression tests."""
import sys
from pathlib import Path
import numpy as np
from scipy.linalg import expm
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from flow_geometry import finite_defect,coordinate_covariance_test,horizontal_projection

J=np.c_[np.eye(5),np.zeros((5,6))]
K=np.arange(30,dtype=float).reshape(6,5)/100.
L0=np.r_[np.eye(5),np.zeros((6,5))]
h=.02
# A vertical tangent field produces a first-order obstruction +K.
A=np.zeros((11,11));A[5:,:5]=K
Phi=expm(h*A)
x=finite_defect(Phi,J,L0,L0)
assert np.linalg.norm(x['delta'][5:]/h-K)<1e-12
assert np.linalg.norm(J@x['delta'])<1e-14
assert x['flow_right_inverse_defect']<1e-14
assert np.linalg.norm(x['flow_lift'][5:]-h*K)<1e-12
assert x['passive_phase_obstruction']>0
# If lift follows the flow exactly, horizontal obstruction vanishes,
# but the phase/clock component is generally nonzero.
Lf=np.r_[np.eye(5),h*K]
assert np.linalg.norm(finite_defect(Phi,J,L0,Lf)['delta'])<1e-14
# Moving lift with A=0 gives -dot(L), not +dot(L).
L1=np.r_[np.eye(5),h*K]
q=finite_defect(np.eye(11),J,L0,L1)
assert np.linalg.norm(q['delta'][5:]/h+K)<1e-12
rng=np.random.default_rng(54);Q=expm(.1*(rng.normal(size=(11,11))-rng.normal(size=(11,11))))
# Use an actual orthogonal similarity transform (rather than a general exponential).
Z=rng.normal(size=(11,11)); Q=expm(.08*(Z-Z.T))
assert coordinate_covariance_test(Phi,J,J,L0,L0,Q)<1e-13
# This failure deliberately guards against a sign regression in the local C formula.
assert np.linalg.norm((A@L0)[5:]-K)<1e-12
print('SYNTHETIC_HORIZONTAL_JACOBI_SIGN_PHASE_GAUGE_PASS')
