#!/usr/bin/env python3
"""Adversarial test: time rephasing is not clock redefinition."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from clock_rephasing import E,setup,finite_probe

def check():
    J=np.zeros((5,11));J[:5,:5]=np.eye(5)
    DV=np.zeros((5,11));DV[:5,5:10]=np.eye(5)
    A=np.zeros((11,11));A[:5,5:10]=np.eye(5);A[10,4]=-3.4
    L0=np.zeros((11,5));L0[:5,:5]=np.eye(5)
    N=np.zeros((11,5));N[5:10,:5]=np.eye(5)
    for scale in (.5,1.,2.):
        q=setup(A,J,DV,L0,np.zeros(5),scale,N)
        assert q['rank']==0
        assert abs(q['source_norm']/scale-3.4)<1e-12
        assert q['control_norm']<1e-13
        assert q['max_covariance_defect']<1e-12
        assert q['no_rephase_normalized_source_deviation']<1e-12
    for axis in (0,4):
        for beta_val in (-.1,-.01,-.001,.001,.01,.1):
            b=np.zeros(5);b[axis]=beta_val
            q=setup(A,J,DV,L0,b,1.,N)
            assert q['rank']==1 and abs(q['control_norm']-abs(beta_val))<1e-12
            assert q['minimal_corrected_source']<1e-12
            assert q['max_covariance_defect']<1e-12
            if axis==4:
                assert abs(q['min_correction_norm']-3.4/abs(beta_val))<1e-8
            # Counterexample: the clock coordinate can be changed, but
            # transforming the ORIGINAL clock covector leaves source intact.
            assert q['passive_source_defect']<1e-12
        # Same xi-dependent Jacobi map can be transformed at both endpoints.
        h=.01;PHI=np.eye(11)+h*A
        q=setup(A,J,DV,L0,b,1.,N)
        f=finite_probe(PHI,J,q,b,1.,h)
        assert f['finite_covariance_error']<1e-11
    try:setup(A,J,DV,L0,np.ones(5),0,N)
    except ValueError:pass
    else:raise AssertionError('NONMONOTONE_CLOCK_ACCEPTED')
    badDV=DV.copy();badDV[4,4]=.5
    q=setup(A,J,badDV,L0,np.array([0,0,0,0,.1]),1,N)
    # With mismatched dJ, the covariant formula must still follow the declared
    # differential data (do not confuse a model check with the tensor identity).
    assert q['max_covariance_defect']<1e-12
    print('SYNTHETIC_PASSIVE_REPHASING_RANK_AND_COUNTERFACTUAL_CLOCK_TEST_PASS')
if __name__=='__main__':check()
