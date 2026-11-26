#!/usr/bin/env python3
"""Q550 v18.54b: horizontal-lift geometry, independent of nonlinear solver.

On physical (q,V) in Euclidean mass-normalized coordinates, the Sasaki-type
product g=|dq|^2+tau^2|dV|^2+mu^2|dTheta|^2 selects fixed-Cartesian-velocity
lift, conditional on the chosen phase-space metric and dTheta convention.
The kinetic Gauss-Newton pullback (DV)^T DV alone has rank <=5 on 11D.
"""
import numpy as np
from scipy.linalg import expm

CONFIG=(0,2,4,6,8)
VELOCITY=(1,3,5,7,9)

def skew(A):return .5*(A-A.T)

def frame_data(z,mx,tsource):
    J=tsource.config_jacobian(z,mx)
    D=tsource.physical_velocity_jacobian(z,mx)
    E=np.zeros((1,11));E[0,10]=1.
    return J,D,E

def kinetic_sasaki(z,mx,tsource,tau=1.0,mu=1.0):
    if tau<=0 or mu<=0:raise ValueError('tau, mu must be positive')
    J,D,E=frame_data(z,mx,tsource)
    W=np.vstack([J,D,E])
    if np.linalg.cond(W)>1e12:raise RuntimeError('LOCAL_PHASE_COORDINATES_ILL_CONDITIONED')
    target=np.vstack([np.eye(5),np.zeros((6,5))])
    L=np.linalg.solve(W,target)
    M=J.T@J+(tau*D).T@(tau*D)+(mu*E).T@(mu*E)
    # Kernel basis: five independent velocity variations plus passive Theta.
    kernel=np.linalg.solve(W,np.vstack([np.zeros((5,6)),np.eye(6)]))
    return L,M,kernel,W

def family_lift(z,mx,tsource,alpha):
    Lc=tsource.tangent_lift(z,mx,'fixed_cartesian_velocity')
    Lg=tsource.tangent_lift(z,mx,'fixed_generalized_velocity')
    return Lc+float(alpha)*(Lg-Lc)

def b0(z,omega,mx,tsource,L,v):
    J,D,E=frame_data(z,mx,tsource)
    v=np.asarray(v,float)
    e=v/np.linalg.norm(v);P=np.eye(5)-np.outer(e,e)
    x=1./(1.+np.exp(-float(z[8])))
    return skew(P@((float(omega)/x)*D@L)@P)

def qcoords(z,mx):
    from scipy.special import expit
    r1,r2=np.exp(z[0]),np.exp(z[4]);t1,t2=z[2],z[6]
    return np.array([r1*np.cos(t1),r1*np.sin(t1),r2*np.cos(t2),r2*np.sin(t2),np.sqrt(mx)*expit(z[8])])

def physical_kinematic_connection(z,f_xi,omega,mx,tsource,v):
    """A *declared* optional connection in physical Cartesian 5D, not canonical.

    Anti-symmetric wedge of physical acceleration and configuration. Normalized
    for numerical sensitivity. eta has an explicitly arbitrary dimensionless
    amplitude. Demonstrates additional connection data changes the lift.
    """
    D=tsource.physical_velocity_jacobian(z,mx)
    x=1./(1.+np.exp(-float(z[8])));rate=omega/x
    a=(D@f_xi)/rate
    q=qcoords(z,mx)
    den=np.sqrt(1.+np.dot(a,a))*np.sqrt(1.+np.dot(q,q))
    return (np.outer(a,q)-np.outer(q,a))/den

def connection_tilt_lift(z,mx,tsource,Gamma,eta):
    """Orthogonal minimum for |dq|^2+tau^2|dV+eta Gamma dq|^2+mu^2|dTheta|^2."""
    J,D,E=frame_data(z,mx,tsource)
    W=np.vstack([J,D,E]);target=np.vstack([np.eye(5),-eta*Gamma,np.zeros((1,5))])
    L=np.linalg.solve(W,target)
    return L

def metric_cost(L,M):return float(np.trace(L.T@M@L))

def gauge_algebra_check(z,mx,tsource,L,B,seed=54):
    rng=np.random.default_rng(seed);A=rng.standard_normal((5,5));Q=expm(.23*skew(A))
    J,D,E=frame_data(z,mx,tsource)
    Jr=Q@J;Dr=Q@D;Lr=L@Q.T
    Jerr=np.linalg.norm(Jr@Lr-np.eye(5))
    Derr=np.linalg.norm(Dr@Lr-Q@(D@L)@Q.T)
    Br=Q@B@Q.T
    return dict(q_right_inverse_error=float(Jerr),velocity_pullback_error=float(Derr),
                bivector_frame_return_error=float(np.linalg.norm(Q.T@Br@Q-B)))
