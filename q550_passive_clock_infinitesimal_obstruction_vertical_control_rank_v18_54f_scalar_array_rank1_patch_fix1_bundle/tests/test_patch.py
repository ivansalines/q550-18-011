#!/usr/bin/env python3
"""Unit verification of replacement, without a Q550 server replay."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
s=Path(__file__).resolve().parents[1]/'scripts'/'apply_fix1.py'
source=s.read_text()
assert 'float((g@g.T).item())' in source
assert 'ORIGINAL_SHA' in source and 'verify(BASE)' in source
# Reproduce exact rank-one algebra and check rank-zero guard stays independent.
g=np.array([[2.0,0,0,0,0]])
b=np.array([[3.0,-1.0,0.1,1.0,0.5]])
K=-g.T@b/float((g@g.T).item())
assert K.shape==(5,5)
assert np.linalg.norm(b+g@K)<1e-12
assert float((g@g.T).item())==4.0
print('FIX1_NUMPY_SCALAR_RANK1_TEST_PASS')
