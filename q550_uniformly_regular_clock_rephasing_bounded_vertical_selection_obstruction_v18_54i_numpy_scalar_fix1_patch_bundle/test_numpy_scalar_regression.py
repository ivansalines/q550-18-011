#!/usr/bin/env python3
"""Regression: NumPy >=2 rejects implicit 1D singleton array -> float casts."""
from pathlib import Path
import sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from geometry_i import evaluate,direct_clock_fd
from clock_families import regular

# Original synthetic geometry, including a nonzero clock tilt.
J=np.zeros((5,11));J[:,:5]=np.eye(5)
L=np.zeros((11,5));L[:5,:]=np.eye(5)
N=np.zeros((11,5));N[5:10,:]=np.eye(5)
A=np.zeros((11,11));A[10,4]=-3.38;A[:5,5:10]=np.eye(5)
DQ=J@A
u=np.array([1.2,0.4,0.1,0.02,0.006])
s=1.7
a=np.array([0.01,0,0,0,0]);H=np.zeros((5,5))
res=evaluate(A,J,DQ,L,N,u,s,a,H)
assert isinstance(res['clock_rate'],float)
assert abs(res['clock_rate']-(s+0.01*u[0]))<1e-14

# Independent finite difference invokes the second fixed rate() scalar cast.
class SyntheticTangent:
    def rhs_material_xi(self,z,phase,omega,kappa,params,torque):
        y=np.zeros(11);y[:10]=0.01*np.arange(10);y[10]=1.5
        return y
    def config_jacobian(self,z,mx):
        return J

def clockfun(q):
    return 0.0, a, H

z=np.zeros(11)
fd=direct_clock_fd(SyntheticTangent(),z,0.0,0.85,1.0,{},None,1.0,clockfun,1e-5)
assert fd.shape==(11,)
assert np.all(np.isfinite(fd))
assert np.max(np.abs(fd))<1e-9
print('SYNTHETIC_NUMPY_SCALAR_ARRAY_FIX1_REGRESSION_PASS',flush=True)
