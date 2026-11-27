import numpy as np
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from clock_curvature_i import symmetric_hessian_to_cancel,gaussian_curvature_bump
u=np.array([1.,2.,3.,4.,5.]);b=np.array([-.2,.3,.8,.4,1.])
H=symmetric_hessian_to_cancel(u,b)
assert np.linalg.norm(H@u+b)<1e-10
_,a,h=gaussian_curvature_bump(np.zeros(5),np.zeros(5),H,.12)
assert np.linalg.norm(a)<1e-12 and np.linalg.norm(h-H)<1e-10
print('V1854L_SYNTHETIC_PASS')
