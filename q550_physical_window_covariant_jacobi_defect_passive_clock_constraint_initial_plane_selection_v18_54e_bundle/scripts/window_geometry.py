#!/usr/bin/env python3
"""Coordinate-covariant conditioned state-frame diagnostics, not an absolute material metric."""
from __future__ import annotations
import numpy as np

E=np.zeros((1,11));E[0,10]=1.0
ECLOCK=np.zeros((11,1));ECLOCK[10,0]=1.0

def frame(z,mx,tangent):
    J=tangent.config_jacobian(z,mx)
    D=tangent.physical_velocity_jacobian(z,mx)
    if J.shape!=(5,11) or D.shape!=(5,11):raise RuntimeError('KINETIC_FRAME_DIMENSIONS')
    B=np.vstack((J,D,E))
    if np.linalg.matrix_rank(B)!=11:raise RuntimeError('SASAKI_FRAME_NOT_FULL_RANK')
    if np.linalg.norm(J@ECLOCK)>2e-12:raise RuntimeError('CLOCK_NOT_VERTICAL')
    return J,D,E,B

def weighted_frame(B,vel_scale=1.,clock_scale=1.):
    if min(vel_scale,clock_scale)<=0:raise ValueError('NONPOSITIVE_METRIC_SCALE')
    return np.diag([1.]*5+[float(vel_scale)]*5+[float(clock_scale)])@B

def norm(M,X):return float(np.linalg.norm(M@X))

def family_lifts(base0,base1,alpha):
    return (1-float(alpha))*base0+float(alpha)*base1

def get_candidates(lifts_a,lifts_b,alpha,families):
    out={k:(lifts_a[k],lifts_b[k]) for k in lifts_a}
    for a,b in families:
        for t in alpha:
            name=f'{a}__{b}__alpha_{t:+.2f}'
            out[name]=(family_lifts(lifts_a[a],lifts_a[b],t),
                       family_lifts(lifts_b[a],lifts_b[b],t))
    return out

def finite_candidate(Phi,J1,B1,L0,L1,h,scales=(1.,1.)):
    W=weighted_frame(B1,*scales)
    T=Phi@L0
    Q=J1@T
    s=np.linalg.svd(Q,compute_uv=False)
    if s[-1]<=1e-10:raise RuntimeError('PROJECTED_FLOW_SINGULAR')
    # Invariance residual after transport of the chosen initial plane.
    delta=(np.eye(11)-L1@J1)@T
    Lflow=T@np.linalg.inv(Q)
    # This correction is a different endpoint plane; never call it exact transported lift.
    Lcorr=Lflow-ECLOCK@(E@Lflow)
    clock=float(np.linalg.norm(E@Lflow))
    corrected=float(np.linalg.norm(E@Lcorr))
    return dict(jacobi_rate=norm(W,delta)/max(norm(W,T),1e-14)/float(h),
        clock_rate=clock/float(h),clock_amplitude=clock,
        finite_vertical_fro=norm(W,delta),
        transported_frame_fro=norm(W,T),
        euclidean_jacobi_normalized=float(np.linalg.norm(delta)/np.linalg.norm(T)),
        corrected_distance=norm(W,Lcorr-Lflow),
        corrected_lift_constraint=float(np.linalg.norm(J1@Lcorr-np.eye(5))),
        corrected_passive_error=corrected,
        transported_phase_constraint=clock,
        flow_condition=float(s[0]/s[-1]),
        projected_flow_identity=float(np.linalg.norm(J1@Lflow-np.eye(5))),
        projected_selected_identity=float(np.linalg.norm(J1@L1-np.eye(5))),
        delta=delta,T=T,Lflow=Lflow)

def pareto_mask(rows,keys=('jacobi_rate','clock_rate')):
    """Numerically strict 2-objective weak Pareto dominance in a declared finite family."""
    pts=np.array([[float(r[k]) for k in keys] for r in rows])
    if not np.all(np.isfinite(pts)):raise RuntimeError('NONFINITE_PARETO_OBJECTIVES')
    p=np.ones(len(pts),dtype=bool)
    for j in range(len(pts)):
        dominates=np.all(pts<=pts[j]+1e-12,axis=1)&np.any(pts<pts[j]-1e-12,axis=1)
        dominates[j]=False
        if np.any(dominates):p[j]=False
    return p

def gauge_covariance(Phi,J1,L0,L1,B1):
    """A nonorthogonal passive coordinate change with correct pullback of the metric."""
    R=np.eye(11)+.027*np.triu(np.ones((11,11)),1)
    Ri=np.linalg.inv(R)
    T=Phi@L0
    delta=(np.eye(11)-L1@J1)@T
    phi2=R@Phi@Ri; J2=J1@Ri; L02=R@L0; L12=R@L1;B2=B1@Ri
    delta2=(np.eye(11)-L12@J2)@(phi2@L02)
    return float(np.linalg.norm(B2@delta2-B1@delta)),float(abs(np.linalg.norm(B2@delta2)-np.linalg.norm(B1@delta)))
