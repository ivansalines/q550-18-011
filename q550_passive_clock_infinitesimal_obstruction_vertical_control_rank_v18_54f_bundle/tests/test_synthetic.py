#!/usr/bin/env python3
"""Adversarial tests of clock-control rank, covariance and finite-horizon sign."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from control_geometry import E,control_data,gauge_test,finite_probe

def check():
    J=np.zeros((5,11));J[:,:5]=np.eye(5)
    L=np.zeros((11,5));L[:5,:]=np.eye(5)
    A=np.zeros((11,11));A[10,0]=3.
    # Rank-zero controller, nonzero configuration source (obstruction).
    r=control_data(A,J,L)
    assert r['rank']==0 and abs(r['source_norm']-3)<1e-12
    assert r['control_norm']<1e-12 and abs(r['min_corrected_residual']-3)<1e-12
    assert r['N'].shape==(11,5)
    assert r['kernel_constraint_error']<1e-12 and r['projector_error']<1e-12
    assert gauge_test(A,J,L,r['N'])<1e-11
    # A different clock convention / physical vertical controller can make the rank one.
    B=A.copy();B[10,5]=2.
    t=control_data(B,J,L)
    assert t['rank']==1 and abs(t['control_norm']-2)<1e-12
    assert t['min_corrected_residual']<1e-12
    assert t['minimum_correction_norm']>1
    # Both source and controller vanish => underdetermined, never an obstruction.
    z=control_data(np.zeros((11,11)),J,L)
    assert z['rank']==0 and z['source_norm']==0
    # Finite first-order consistency under an exactly constant simple clock source.
    h=.01;Phi=np.eye(11)+h*A
    f=finite_probe(Phi,J,L,A,h)
    assert f['clock_first_order_error']<1e-12
    assert abs(f['clock_rate']-3)<1e-12
    assert f['flow_identity_error']<1e-12
    # Deliberate wrong dimensions must fail.
    try:control_data(np.eye(10),J,L)
    except ValueError:pass
    else:raise AssertionError('SHAPE_GUARD_MISSING')
    print('SYNTHETIC_CLOCK_CONTROL_RANK_GAUGE_FINITE_JACOBI_PASS')
if __name__=='__main__':check()
