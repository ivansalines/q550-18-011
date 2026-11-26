#!/usr/bin/env python3
"""Q550 v18.54i — exact synthetic proof, adversarial and FD checks."""
import sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from clock_families import regular,chirp,gaussian_curvature_bump,symmetric_hessian_to_cancel,q_from_z
from geometry_i import E,evaluate

def test():
    rng=np.random.default_rng(123)
    # Synthetic 11D, 5D configuration, 5D vertical, one clock.
    J=np.zeros((5,11));J[:,:5]=np.eye(5)
    L=np.zeros((11,5));L[:5,:]=np.eye(5)
    N=np.zeros((11,5));N[5:10,:]=np.eye(5)
    A=np.zeros((11,11));A[10,4]=-3.38;A[:5,5:10]=np.eye(5)
    DQ=J@A
    u=np.array([1.2,0.4,0.1,0.02,0.006]);s=1.7
    anchor=np.array([0.,0.2,-0.8,0.4,0.47]);q=anchor+np.array([.3,.1,.4,.02,.05])
    for family in ['affine_q1','affine_q5','sin_q1_k2','sin_q5_k1','tanh_q1','rational_q5','cross_sine_q1_q5']:
        f,a,H=regular(family,.03,q,anchor)
        assert np.linalg.norm(a)<=.03000001
        assert np.linalg.norm(H,ord=2)<=.03000001
        info=evaluate(A,J,DQ,L,N,u,s,a,H)
        assert info['covariance_defect']<1e-12
        for cap in [1.,100.,1000.]:
            assert info['exact_cap_residual'](cap)+1e-10>=info['conservative_cap_bound'](cap)
        if family=='affine_q1':
            assert info['rank']==1
            assert info['minimum_correction_norm']>1.
    # Nonuniform C2: grad->0 but Hessian is not uniformly small.
    for e in [0.1,.01,.001]:
        _,a,H=chirp('chirp_q1',e,q,anchor)
        assert np.linalg.norm(a)<=e+1e-12
        assert np.linalg.norm(H,ord=2)<=1+1e-12
    # Exact anchored curvature escape at zero grad and finite Hessian.
    orig=(E@A@L).ravel()
    H=symmetric_hessian_to_cancel(u,orig)
    for w in [0.05,0.02,0.008]:
        f,a,HH=gaussian_curvature_bump(anchor,anchor,H,w)
        assert abs(f)<1e-12 and np.linalg.norm(a)<1e-12
        assert np.linalg.norm(HH-H)<1e-12
        info=evaluate(A,J,DQ,L,N,u,s,a,HH)
        assert info['source_norm']<1e-12
        assert info['control_norm']<1e-12
        assert info['rank']==0
    # Basic symmetric derivative test for nonquadratic families.
    for fam in ['sin_q1_k2','rational_q5','cross_sine_q1_q5']:
        f,a,H=regular(fam,.03,q,anchor); hh=1e-6
        approx=np.column_stack([(regular(fam,.03,q+hh*np.eye(5)[k],anchor)[1]-regular(fam,.03,q-hh*np.eye(5)[k],anchor)[1])/(2*hh) for k in range(5)])
        assert np.linalg.norm(approx-H)<1e-8
    print('SYNTHETIC_UNIFORM_C2_RANK_CURVATURE_COVARIANCE_FD_PASS',flush=True)
if __name__=='__main__':test()
