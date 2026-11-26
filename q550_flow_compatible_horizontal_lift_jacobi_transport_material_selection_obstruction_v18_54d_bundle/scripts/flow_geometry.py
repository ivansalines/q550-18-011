#!/usr/bin/env python3
"""Q550 v18.54d: flow-compatibility geometry for right-inverse horizontal lifts.

The returned 11D transport is conditional on trace-reconstructed external phase
and on a selected lift. This is NOT a unique material connection.
"""
import numpy as np
from scipy.integrate import solve_ivp

NSTATE=11; NCONFIG=5
LIFT_NAMES=('cartesian','generalized','sasaki','semispray','energy_shell','energy_shell_eta_0.5')


def lift_at(z, phase, omega, kappa, params, torque, tangent, bgeom, vgeom, name):
    mx=params['m_x']; J,D,E=bgeom.frame_data(z,mx,tangent)
    if name=='cartesian':return bgeom.family_lift(z,mx,tangent,0.)
    if name=='generalized':return bgeom.family_lift(z,mx,tangent,1.)
    if name=='sasaki':return bgeom.kinetic_sasaki(z,mx,tangent)[0]
    V=torque.embed(np.asarray(z)[None,:10],mx)[1][0]
    q=torque.embed(np.asarray(z)[None,:10],mx)[0][0]
    phys=vgeom.physical(q,V,phase,kappa,params)
    if name=='semispray':return vgeom.semispray_lift(J,D,E,-phys['damp'])
    if name=='energy_shell':return vgeom.energy_shell_lift(J,D,E,phys['grad_q'],V)
    if name=='energy_shell_eta_0.5':
        fxi=tangent.rhs_material_xi(z,phase,omega,kappa,params,torque)
        gamma=bgeom.physical_kinematic_connection(z,fxi,omega,mx,tangent,V)
        return vgeom.energy_shell_lift(J,D,E,phys['grad_q'],V,eta=.5,Gamma=gamma)
    raise KeyError(name)


def horizontal_projection(J,L):
    if J.shape!=(5,11) or L.shape!=(11,5):raise ValueError('LIFT_SHAPES')
    return np.eye(11)-L@J


def local_defect(z, phase, phase_rate, omega, kappa, params, torque,
                 tangent, bgeom, vgeom, name, derivative_eps=1e-5, ztrace_derivative=None):
    """C=(I-LJ)(A L - D_xi L); exact for a trace satisfying z'=f.
    D_xi L is the *model-flow* total derivative, including external-phase rate.
    """
    f=tangent.rhs_material_xi(z,phase,omega,kappa,params,torque)
    A=tangent.jacobian_11d(z,phase,omega,kappa,params,torque)
    mx=params['m_x'];J=tangent.config_jacobian(z,mx)
    L=lift_at(z,phase,omega,kappa,params,torque,tangent,bgeom,vgeom,name)
    eps=float(derivative_eps)
    Lp=lift_at(z+eps*f,phase+eps*phase_rate,omega,kappa,params,torque,tangent,bgeom,vgeom,name)
    Lm=lift_at(z-eps*f,phase-eps*phase_rate,omega,kappa,params,torque,tangent,bgeom,vgeom,name)
    dL=(Lp-Lm)/(2*eps)
    P=horizontal_projection(J,L)
    C=P@(A@L-dL)
    Ctrace=C
    if ztrace_derivative is not None:
        ztr=np.asarray(ztrace_derivative,float)
        Ltp=lift_at(z+eps*ztr,phase+eps*phase_rate,omega,kappa,params,torque,tangent,bgeom,vgeom,name)
        Ltm=lift_at(z-eps*ztr,phase-eps*phase_rate,omega,kappa,params,torque,tangent,bgeom,vgeom,name)
        Ctrace=P@(A@L-(Ltp-Ltm)/(2*eps))
    E=np.zeros((1,11));E[0,10]=1.
    return dict(C=C,Ctrace=Ctrace,L=L,J=J,A=A,f=f,dL=dL,
        model_trace_local_difference=float(np.linalg.norm(C-Ctrace)),
        trace_conditioned_fro=float(np.linalg.norm(Ctrace)),
        constraint_defect=float(np.linalg.norm(J@L-np.eye(5))),
        config_vertical_error=float(np.linalg.norm(J@C)),
        phase_obstruction=float(np.linalg.norm(E@C)),
        total_fro=float(np.linalg.norm(C)),
        velocity_defect_fro=float(np.linalg.norm(tangent.physical_velocity_jacobian(z,mx)@C)),
        tangent_map_condition=float(np.linalg.cond(L)))


def frozen_midpoint_variational(z_of_xi,phase_of_xi,omega,kappa,params,torque,tangent,t,h):
    mid=t+0.5*h
    A=tangent.jacobian_11d(np.asarray(z_of_xi(mid)),float(phase_of_xi(mid)),omega,kappa,params,torque)
    from scipy.linalg import expm
    return expm(h*A)


def jacobi_propagator(z_of_xi,phase_of_xi,omega,kappa,params,torque,tangent,t,h,
                     rtol=1e-9,atol=1e-11):
    """Solve *linear* 11D variational IVP along an existing archived trajectory.
    No nonlinear Q550 IVP is restarted; the trace is held fixed.
    """
    def rhs(s,flatten):
        A=tangent.jacobian_11d(np.asarray(z_of_xi(s)),float(phase_of_xi(s)),omega,kappa,params,torque)
        return (A@flatten.reshape(11,11)).ravel()
    sol=solve_ivp(rhs,(t,t+h),np.eye(11).ravel(),method='DOP853',rtol=rtol,atol=atol,
                  max_step=h/4)
    if not sol.success:raise RuntimeError('JACOBI_IVP_FAILED '+sol.message)
    return sol.y[:,-1].reshape(11,11),dict(nfev=int(sol.nfev),naccepted=int(len(sol.t)-1))


def finite_defect(Phi,J1,L0,L1,D1=None):
    """Defect of flow-invariance of H=range(L), plus exactly transported lift.
    The flow-induced lift is a right inverse but need not satisfy delta Theta=0.
    """
    T=Phi@L0
    Q=J1@T
    s=np.linalg.svd(Q,compute_uv=False)
    if s[-1]<1e-10:raise RuntimeError('FLOW_PROJECTED_BASIS_SINGULAR')
    Pf=horizontal_projection(J1,L1)
    Delta=Pf@T
    Lflow=T@np.linalg.inv(Q)
    E=np.zeros((1,11));E[0,10]=1.
    return dict(delta=Delta, flow_lift=Lflow,
        relative_defect=float(np.linalg.norm(Delta)/np.linalg.norm(T)),
        absolute_defect=float(np.linalg.norm(Delta)),
        config_defect=float(np.linalg.norm(J1@Delta)),
        flow_right_inverse_defect=float(np.linalg.norm(J1@Lflow-np.eye(5))),
        passive_phase_obstruction=float(np.linalg.norm(E@Lflow)),
        phase_defect=float(np.linalg.norm(E@Delta)),
        velocity_defect=float(np.linalg.norm(D1@Delta)) if D1 is not None else float('nan'),
        projected_basis_condition=float(s[0]/s[-1]),
        selected_lift_distance=float(np.linalg.norm(Lflow-L1)))


def coordinate_covariance_test(Phi,J0,J1,L0,L1,R):
    """Passive constant 11D state basis change by orthogonal R. Algebraic only."""
    # Transform tangent and lift consistently: Phi'=R Phi R^T, J'=J R^T, L'=R L.
    Phi2=R@Phi@R.T; J2=J1@R.T; L02=R@L0; L12=R@L1
    a=finite_defect(Phi,J1,L0,L1);b=finite_defect(Phi2,J2,L02,L12)
    return float(np.linalg.norm(b['delta']-R@a['delta']))
