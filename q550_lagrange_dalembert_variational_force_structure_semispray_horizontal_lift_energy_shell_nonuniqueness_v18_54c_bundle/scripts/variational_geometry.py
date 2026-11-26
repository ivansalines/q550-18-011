#!/usr/bin/env python3
"""v18.54c: explicit forced mechanical structure in mass-normalized physical 5D.

No claim of a conservative action for the complete Q550 model: radial/x damping,
external forcing phase and the nonpotential x-activity are retained literally.
"""
import numpy as np


def skew(a):
    return 0.5*(a-a.T)


def physical(q,v,phase,kappa,p):
    q=np.asarray(q,float);v=np.asarray(v,float)
    mx=float(p['m_x']);rt=np.sqrt(mx)
    e1=q[:2]/np.linalg.norm(q[:2]);e2=q[2:4]/np.linalg.norm(q[2:4])
    t1=np.array([-e1[1],e1[0]]);t2=np.array([-e2[1],e2[0]])
    r1=np.linalg.norm(q[:2]);r2=np.linalg.norm(q[2:4]);x=q[4]/rt
    if x<=0 or x>=1 or min(r1,r2)<=0:raise ValueError('UNPHYSICAL_Q_FOR_ENERGY')
    D=np.arctan2(e1[1],e1[0])+np.arctan2(e2[1],e2[0])-p['phi0']-phase
    c,s=np.cos(D),np.sin(D)
    rd1=np.dot(v[:2],e1);rd2=np.dot(v[2:4],e2);xd=v[4]/rt
    def dU(r):return 2*r-2.4*r*r+0.8*r**3-p['e_reserve']**2/r**3
    def U(r):return r*r-.8*r**3+.2*r**4+p['e_reserve']**2/(2*r*r)
    db=p['barrier_B']*(2*x-1)/(x*(1-x))
    F=np.zeros(5)
    F[:2]=(-dU(r1)-kappa*x*r2*c-p['gamma_rho']*rd1)*e1+(kappa*x*r2*s)*t1
    F[2:4]=(-dU(r2)-kappa*x*r1*c-p['gamma_rho']*rd2)*e2+(kappa*x*r1*s)*t2
    F[4]=(-db+p['mu_x']*r1*r2*s-p['gamma_x']*xd)/rt
    G=np.zeros(5)
    G[:2]=(dU(r1)+kappa*x*r2*c)*e1-(kappa*x*r2*s)*t1
    G[2:4]=(dU(r2)+kappa*x*r1*c)*e2-(kappa*x*r1*s)*t2
    G[4]=(db+kappa*r1*r2*c)/rt
    # Hessian of Rayleigh dissipation with respect to the physical velocity.
    Damp=np.zeros((5,5));Damp[:2,:2]=p['gamma_rho']*np.outer(e1,e1)
    Damp[2:4,2:4]=p['gamma_rho']*np.outer(e2,e2)
    Damp[4,4]=p['gamma_x']/mx
    Ek=.5*float(v@v)
    Ep=U(r1)+U(r2)-p['barrier_B']*np.log(x*(1-x))+kappa*x*r1*r2*c
    # dE/dt = v dot F + gradient_q E dot v + d_phase E * phase_dot
    dphase=kappa*x*r1*r2*s
    work_no_phase=(-p['gamma_rho']*(rd1**2+rd2**2)
        -p['gamma_x']*xd**2+xd*r1*r2*(p['mu_x']*s+kappa*c))
    curl_analytic=-r2/rt*(kappa*c+p['mu_x']*s)
    active=np.zeros(5);active[4]=r1*r2*(p['mu_x']*s+kappa*c)/rt
    dalembert_defect=float(np.linalg.norm(F+G+Damp@v-active))
    return dict(q=q,v=v,F=F,grad_q=G,damp=Damp,energy=Ek+Ep,
        dE_dphase=dphase,work_no_phase=work_no_phase,
        coupling_curl=curl_analytic,active=active,dalembert_defect=dalembert_defect,
        Delta=D,rd1=rd1,rd2=rd2,xd=xd)


def numerical_jac_v(q,v,phase,kappa,p,h):
    out=np.empty((5,5))
    for j in range(5):
        d=np.zeros(5);d[j]=h
        out[:,j]=(physical(q,v+d,phase,kappa,p)['F']-
                  physical(q,v-d,phase,kappa,p)['F'])/(2*h)
    return out


def numerical_cross_curl(q,v,phase,kappa,p,h):
    e1=q[:2]/np.linalg.norm(q[:2])
    d=np.zeros(5);d[4]=h
    dr1=np.r_[h*e1,np.zeros(3)]
    dFr1_dx=(physical(q+d,v,phase,kappa,p)['F'][:2]@
             e1-physical(q-d,v,phase,kappa,p)['F'][:2]@e1)/(2*h)
    dFx_dr1=(physical(q+dr1,v,phase,kappa,p)['F'][4]-
             physical(q-dr1,v,phase,kappa,p)['F'][4])/(2*h)
    return float(dFr1_dx-dFx_dr1)


def lifted_from_q_v(J,D,E,dV):
    W=np.vstack([J,D,E]);target=np.vstack([np.eye(5),dV,np.zeros((1,5))])
    return np.linalg.solve(W,target)


def semispray_lift(J,D,E,Fv):
    """Canonical semispray nonlinear connection in flat mass coordinates,
    fixed physical time/drive phase: N= -1/2 dF/dV, delta V=-N delta q.
    Convention is declared; does not prove a unique material lift.
    """
    return lifted_from_q_v(J,D,E,0.5*Fv)


def energy_shell_lift(J,D,E,gradq,v,eta=0.0,Gamma=None):
    n=float(v@v)
    if n<1e-10:raise ValueError('V_NEAR_ZERO_ENERGY_LIFT')
    deltaV=-np.outer(v,gradq)/n
    if eta:
        P=np.eye(5)-np.outer(v,v)/n
        deltaV=deltaV+eta*P@Gamma
    return lifted_from_q_v(J,D,E,deltaV)


def symplectic_vertical_nullity():
    """For canonical dq^dp, the vertical space is Lagrangian, not a unique
    symplectic-orthogonal horizontal complement."""
    O=np.zeros((5,5));I=np.eye(5)
    Omega=np.block([[O,I],[-I,O]])
    vertical=np.vstack([O,I])
    return np.linalg.norm(vertical.T@Omega@vertical),np.linalg.matrix_rank(vertical.T@Omega)
