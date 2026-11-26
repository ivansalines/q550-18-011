#!/usr/bin/env python3
"""Exact linear-algebra audit of the constrained passive-clock control."""
from __future__ import annotations
import numpy as np

E=np.zeros((1,11));E[0,10]=1.


def control_data(A,J,L0,absolute_tol=1e-10,relative_tol=1e-9):
    """Return independent tests of the clock-control rank on V=ker[J;E]."""
    if A.shape!=(11,11) or J.shape!=(5,11) or L0.shape!=(11,5):
        raise ValueError('CLOCK_CONTROL_DIMENSIONS')
    H=np.vstack((J,E))
    u,s,vh=np.linalg.svd(H,full_matrices=True)
    if s[-1]<1e-9:raise RuntimeError('CONSTRAINT_RANK_NOT_SIX')
    N=vh[6:,:].T
    if N.shape!=(11,5):raise RuntimeError('VERTICAL_DIMENSION_NOT_FIVE')
    PV=np.eye(11)-H.T@np.linalg.solve(H@H.T,H)
    ea=E@A
    g=ea@N
    b=ea@L0
    err_constraint=float(np.linalg.norm(H@N))
    err_lift=float(np.linalg.norm(H@L0-np.vstack((np.eye(5),np.zeros((1,5))))))
    err_projector=float(abs(np.linalg.norm(ea@PV)-np.linalg.norm(g)))
    coeff=ea@H.T@np.linalg.inv(H@H.T)
    err_rowspan=float(np.linalg.norm(ea-coeff@H))
    tol=max(absolute_tol,relative_tol*float(np.linalg.norm(ea)))
    # Rank of a 1x5 control row is 0 or 1. Use a declared absolute
    # threshold, NEVER np.linalg.matrix_rank() with changing default tol.
    rank=int(np.linalg.norm(g)>tol)
    if rank:
        # K=-g.T b / ||g||^2 solves g K=-b (minimum Frobenius norm).
        K=-g.T@b/float((g@g.T).item())
        corrected=b+g@K
        min_res=float(np.linalg.norm(corrected))
        correction_norm=float(np.linalg.norm(K))
    else:
        min_res=float(np.linalg.norm(b))
        correction_norm=float('nan')
    return dict(H=H,N=N,PV=PV,g=g,b=b,coeff=coeff,rank=rank,
                control_norm=float(np.linalg.norm(g)),source_norm=float(np.linalg.norm(b)),
                rowspace_error=err_rowspan,projector_error=err_projector,
                kernel_constraint_error=err_constraint,lift_error=err_lift,
                h_smallest_sv=float(s[-1]),control_tolerance=float(tol),
                min_corrected_residual=min_res,minimum_correction_norm=correction_norm)


def gauge_test(A,J,L,N):
    """Use a nonorthogonal constant R and test tensorial clock controls."""
    R=np.eye(11)+.027*np.triu(np.ones((11,11)),1)
    Ri=np.linalg.inv(R)
    Ap=R@A@Ri; Jp=J@Ri; Ep=E@Ri
    # The supplied pushed N need not be Euclidean orthonormal: the
    # clock-control map is a tensor on the vertical space.
    err_g=float(np.linalg.norm(Ep@Ap@(R@N)-E@A@N))
    err_b=float(np.linalg.norm(Ep@Ap@(R@L)-E@A@L))
    err_constraints=float(np.linalg.norm(Jp@(R@L)-np.eye(5))+np.linalg.norm(Ep@(R@L)))
    return max(err_g,err_b,err_constraints)


def finite_probe(Phi,J1,L0,A0,h):
    if Phi.shape!=(11,11) or J1.shape!=(5,11) or L0.shape!=(11,5):
        raise ValueError('FINITE_PROBE_DIMENSIONS')
    T=Phi@L0
    Q=J1@T
    ss=np.linalg.svd(Q,compute_uv=False)
    if ss[-1]<1e-9:raise RuntimeError('PROJECTED_JACOBI_FLOW_SINGULAR')
    Lflow=np.linalg.solve(Q.T,T.T).T
    clock_row=(E@Lflow)/h
    local_row=E@A0@L0
    return dict(clock_row=clock_row,local_row=local_row,
                clock_rate=float(np.linalg.norm(clock_row)),
                clock_first_order_error=float(np.linalg.norm(clock_row-local_row)),
                projected_condition=float(ss[0]/ss[-1]),
                flow_identity_error=float(np.linalg.norm(J1@Lflow-np.eye(5))))
