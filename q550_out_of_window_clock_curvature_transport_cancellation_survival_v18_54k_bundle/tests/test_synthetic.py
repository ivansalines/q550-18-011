#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from clock_curvature_i import gaussian_curvature_bump
q=np.array([.2,.3,-.1,.4,0.]);H=np.eye(5)*.3
f,g,h=gaussian_curvature_bump(q,q,H,.12)
assert abs(f)<1e-12 and np.linalg.norm(g)<1e-12 and np.linalg.norm(h-H)<1e-12
print('SYNTHETIC_CURVATURE_PASS')
