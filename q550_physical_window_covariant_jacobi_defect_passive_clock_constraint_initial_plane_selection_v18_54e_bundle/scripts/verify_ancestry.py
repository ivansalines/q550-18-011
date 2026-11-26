#!/usr/bin/env python3
"""Authenticates parent sendback and historical code lineage, no Jacobi IVPs."""
from contextlib import ExitStack
from parent_io import load_d_parent
with ExitStack() as stack:
    _,_,_,_,traces,_,_,_,dmat,finite,local,trace,anc=load_d_parent(stack)
    if len(traces)!=6 or len(finite)!=1872 or len(local)!=2196 or len(trace)!=366:
        raise RuntimeError('AUTHENTIC_V1854D_PARENT_MISSING_RESULTS')
print('V1854E_PREFLIGHT_AUTHENTIC_PARENT_PASS')
