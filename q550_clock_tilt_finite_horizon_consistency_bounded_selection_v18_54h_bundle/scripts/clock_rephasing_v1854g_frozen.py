#!/usr/bin/env python3
"""Clock covectors, clock-definition sensitivity, full tangent push-forward.

These are distinct operations:
 (A) Passive coordinate relabeling carries the original physical clock covector.
 (B) Redefining the clock itself as tau=a*theta+beta.q changes the clock constraint.
Do NOT identify (B) with a passive change of units.
"""
from __future__ import annotations
import numpy as np
E=np.zeros((1,11));E[0,10]=1.
ETHETA=E.T

def setup(A,J,DV,L0,beta,scale,N,atol=1e-10,rtol=1e-9):
    if A.shape!=(11,11) or J.shape!=(5,11) or DV.shape!=(5,11) or L0.shape!=(11,5) or N.shape!=(11,5):
        raise ValueError('GEOMETRY_SHAPE_MISMATCH')
    beta=np.asarray(beta,float).reshape(1,5);scale=float(scale)
    if scale<=0:raise ValueError('CLOCK_SCALE_NOT_POSITIVE')
    new_cov=scale*E+beta@J
    # Canonical original L0 satisfies JL0=I, EL0=0.
    L=L0-ETHETA@(new_cov@L0/scale)
    if np.linalg.norm(np.vstack((J,new_cov))@L-np.vstack((np.eye(5),np.zeros((1,5)))))>2e-9:
        raise RuntimeError('REPHASE_LIFT_CONSTRAINT_BREACH')
    if np.linalg.norm(np.vstack((J,new_cov))@N)>2e-9:
        raise RuntimeError('VERTICAL_KERNEL_CHANGED')
    # D_z d(tau)/d(xi), accounting for the changing J along the trajectory.
    clock_derivative=scale*E@A+beta@DV
    control=clock_derivative@N
    source=clock_derivative@L
    c_norm=float(np.linalg.norm(control));b_norm=float(np.linalg.norm(source))
    tol=max(atol,rtol*float(np.linalg.norm(clock_derivative)))
    rank=int(c_norm>tol)
    if rank:
        correction=-control.T@source/(control@control.T).item()
        residual=float(np.linalg.norm(source+control@correction))
        min_correction=float(np.linalg.norm(correction))
    else:
        correction=np.zeros((5,5))
        residual=b_norm
        min_correction=None
    # R= D_z (q, velocities, theta') in the legacy coordinate representation.
    R=np.eye(11);R[10,:]=new_cov
    Ri=np.linalg.inv(R)
    # dJ/dxi=DV-JA: derivative of qdot=V along the authenticated model.
    dotR=np.zeros((11,11));dotR[10,:]=beta@(DV-J@A)
    Ap=R@A@Ri+dotR@Ri
    # (A): change of coordinates WITHOUT changing what counts as physical time.
    original_clock_cov=E@Ri
    derivative_original_clock_cov=-original_clock_cov@dotR@Ri
    pushed=(original_clock_cov@Ap+derivative_original_clock_cov)
    pass_source_err=float(np.linalg.norm(pushed@R@L0-E@A@L0))
    pass_control_err=float(np.linalg.norm(pushed@R@N-E@A@N))
    # (B): genuinely redefining the clock to theta'=a theta+ beta q.
    red_source_err=float(np.linalg.norm(E@Ap@R@L-source))
    red_control_err=float(np.linalg.norm(E@Ap@R@N-control))
    max_cov=max(pass_source_err,pass_control_err,red_source_err,red_control_err)
    return dict(L=L,R=R,Ap=Ap,new_cov=new_cov,clock_derivative=clock_derivative,
                control=control,source=source,control_norm=c_norm,source_norm=b_norm,
                rank=rank,control_tolerance=tol,correction=correction,
                minimal_corrected_source=residual,min_correction_norm=min_correction,
                max_covariance_defect=max_cov,passive_source_defect=pass_source_err,
                passive_control_defect=pass_control_err,
                redefined_source_defect=red_source_err,redefined_control_defect=red_control_err,
                no_rephase_normalized_source_deviation=float(np.linalg.norm(source/scale-E@A@L0)))

def finite_probe(Phi,J1,setup0,beta,scale,h):
    if Phi.shape!=(11,11) or J1.shape!=(5,11) or h<=0:raise ValueError('FINITE_SHAPE_OR_H')
    beta=np.asarray(beta,float).reshape(1,5)
    L=setup0['L'];T=Phi@L;Q=J1@T
    singular=np.linalg.svd(Q,compute_uv=False)
    if singular[-1]<1e-9:raise RuntimeError('FINITE_REPHASE_PROJECTED_SINGULAR')
    Linv=np.linalg.solve(Q.T,T.T).T
    cov1=scale*E+beta@J1
    rate=cov1@Linv/h
    local=setup0['source']
    R0=setup0['R'];R1=np.eye(11);R1[10,:]=cov1
    Phip=R1@Phi@np.linalg.inv(R0)
    # Check covariance with explicit endpoint-relabeling (not a new propagator).
    Lp=R0@L
    translated=Phip@Lp
    Qp=J1@np.linalg.inv(R1)@translated
    Linvp=np.linalg.solve(Qp.T,translated.T).T
    covariance=float(np.linalg.norm(E@Linvp/h-rate))
    return dict(clock_rate=float(np.linalg.norm(rate)),local_clock_rate=float(np.linalg.norm(local)),
                finite_to_local_error=float(np.linalg.norm(rate-local)),
                finite_covariance_error=covariance,projected_condition=float(singular[0]/singular[-1]),
                flow_right_inverse_error=float(np.linalg.norm(J1@Linv-np.eye(5))))
