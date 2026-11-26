#!/usr/bin/env python3
"""Analytic zero-lag complementary generator for Q550 (trace-conditioned).

The archived 11D dynamics obey q'(xi) = omega/x * V(z), with physical
Cartesian velocity V and x=expit(z_8). For horizontal right-inverse L,
F_h = Dq(z(xi+h)) Dphi_h L has derivative at h=0 equal to
D_z(q') L. Its skew projection to e^perp is B0.

Consequently B0 = P skew[(omega/x) D_z V L] P, because the clock-rate
variation is V Dz D_z(omega/x) L and vanishes under P on both sides.

This is an exact infinitesimal identity of this chosen lift and embedding,
NOT an identification of unique material frame transport.
"""
import numpy as np


def skew(A):
    return .5*(A-A.T)


def analytic_generator(z, omega, params, torque, tsource, mode):
    z=np.asarray(z,float)
    L=tsource.tangent_lift(z, params['m_x'], mode)
    DV=tsource.physical_velocity_jacobian(z,params['m_x'])
    v=np.asarray(torque.embed(z[None,:10],params['m_x'])[1][0],float)
    speed=float(np.linalg.norm(v))
    if speed<=1e-10: raise RuntimeError('ZERO_KINETIC_SPEED')
    e=v/speed;P=np.eye(5)-np.outer(e,e)
    x=float(1/(1+np.exp(-z[8])))
    rate=float(omega/x)
    # D_z q' = (omega/x) DV + V Dz D_z(omega/x)
    d_rate=np.zeros(11); d_rate[8]=-rate*(1-x)
    full=rate*(DV@L)+np.outer(v,d_rate@L)
    B=skew(P@full@P)
    reduced=skew(P@(rate*(DV@L))@P)
    return B, dict(speed=speed,zero_lift_velocity_defect=float(np.linalg.norm(DV@L)),
       clock_projected_defect=float(np.linalg.norm(B-reduced)),
       projector_tangency=float(np.linalg.norm(B@e)),
       rate=rate), full


def lift_difference(z,omega,params,torque,tsource):
    bc,dc,_=analytic_generator(z,omega,params,torque,tsource,'fixed_cartesian_velocity')
    bg,dg,_=analytic_generator(z,omega,params,torque,tsource,'fixed_generalized_velocity')
    return bc,bg,dc,dg


def directional_jacobian_consistency(z, phase, omega, kappa, params, torque,tsource,eps=3e-6):
    """Independent FD derivative of Dq(z)·flow in the variational identity."""
    f=tsource.rhs_material_xi(z,phase,omega,kappa,params,torque)
    A=tsource.jacobian_11d(z,phase,omega,kappa,params,torque)
    JJ=lambda y:tsource.config_jacobian(y,params['m_x'])
    dJ=(JJ(z+eps*f)-JJ(z-eps*f))/(2*eps)
    out={}
    for mode in ('fixed_cartesian_velocity','fixed_generalized_velocity'):
        L=tsource.tangent_lift(z,params['m_x'],mode)
        Fprime=(dJ+JJ(z)@A)@L
        target=analytic_generator(z,omega,params,torque,tsource,mode)[2]
        out[mode]=float(np.linalg.norm(Fprime-target)/max(1,float(np.linalg.norm(target))))
    return out


def rotation_pullback_check(B,seed=42):
    rng=np.random.default_rng(seed)
    U,_,Vt=np.linalg.svd(rng.standard_normal((5,5)));Q=U@Vt
    if np.linalg.det(Q)<0:Q[:,-1]*=-1
    moved=Q@B@Q.T
    return float(np.linalg.norm(Q.T@moved@Q-B)),float(np.linalg.norm(moved+moved.T))
