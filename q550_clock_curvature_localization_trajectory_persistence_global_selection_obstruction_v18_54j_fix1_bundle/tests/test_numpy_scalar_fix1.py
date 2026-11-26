#!/usr/bin/env python3
"""NumPy >=2 regression: E@A@E.T gives a 1x1 ndarray, not a scalar."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
E=np.zeros((1,11));E[0,10]=1.
A=np.zeros((11,11));A[10,10]=3e-11
a=E@A@E.T
assert a.shape==(1,1)
assert abs(float(a.item())-3e-11)<1e-20
script=(root/'scripts/trajectory_j.py').read_text()
assert 'float((E@A@E.T).item())' in script
assert 'float(E@A@E.T)' not in script
print('V1854J_FIX1_NUMPY_1X1_SCALAR_REGRESSION_PASS')
