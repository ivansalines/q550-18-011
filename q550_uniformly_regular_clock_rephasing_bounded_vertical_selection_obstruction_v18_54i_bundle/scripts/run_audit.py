#!/usr/bin/env python3
"""Q550-v18.54i: uniformly C2-regular clocks vs C1-small curvature adversaries.
All local physical evaluations reuse authenticated h-r1 trajectory interpolation;
NO nonlinear IVPs and NO Jacobi IVPs are integrated here.
"""
from __future__ import annotations
import argparse,csv,json,math,hashlib
from pathlib import Path
from collections import defaultdict
from contextlib import ExitStack
import numpy as np
from scipy.interpolate import CubicSpline
from parent_r1 import ROOT,CFG,authenticated_parent
from clock_families import q_from_z,regular,chirp,symmetric_hessian_to_cancel,gaussian_curvature_bump
from geometry_i import E,evaluate,direct_clock_fd
OUT=ROOT/'results'

def native(obj):
    if isinstance(obj,np.generic):return native(obj.item())
    if isinstance(obj,np.ndarray):return native(obj.tolist())
    if isinstance(obj,dict):return {str(k):native(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):return [native(x) for x in obj]
    if isinstance(obj,float) and not np.isfinite(obj):raise RuntimeError('NONFINITE_REPORT')
    return obj

def write_csv(name,rows):
    if not rows:raise RuntimeError('EMPTY_RESULTS '+name)
    with (OUT/name).open('w',newline='',encoding='utf8') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),extrasaction='raise');w.writeheader();w.writerows(rows)

def run(smoke=False):
    with ExitStack() as stack:
        p=authenticated_parent(stack)
        tangent=p['tangent'];zmod=p['zmod'];torque=p['torque'];d=p['d']
        params=zmod.CFG['parameters'];mx=float(params['m_x'])
        cases=sorted(p['traces'])
        if len(cases)!=6:raise RuntimeError('WRONG_PHYSICAL_CASE_COUNT')
        times=defaultdict(list)
        for r in p['r1_nodes']:times[r['case']].append(float(r['xi']))
        for case in cases:
            times[case]=sorted(set(times[case]))
            if len(times[case])!=18:raise RuntimeError('WRONG_NODE_COUNT '+case)
        case0=CFG['anchor_case'];t0=CFG['anchor_xi']
        xi0,z0,_,source0=p['traces'][case0]
        anchor_z=CubicSpline(xi0,z0,axis=0)(t0)
        anchor_q=q_from_z(anchor_z,mx)
        if smoke:
            cases=[case0]
        regular_rows=[];caps=[];nonuniform=[];bumps=[];fd_rows=[];case_summary=[]
        max_cov=0.;max_fd=0.;max_parent_replay=0.;min_s=1e99;min_b=1e99
        old_lookup={(r['case'],round(float(r['xi']),9),int(r['direction']),int(r['sign']),round(float(r['beta_norm']),9)):r for r in p['r1_selection']}
        anchor_H=None;center_cache={}
        # Compute the same anchor tensor with the genuine full model and cartesian lift.
        def state(case,t):
            if (case,round(t,10)) in center_cache:return center_cache[(case,round(t,10))]
            xi,z,_,src=p['traces'][case]
            zv=np.asarray(CubicSpline(xi,z,axis=0,extrapolate=False)(t),float)
            kappa=float(zmod.CFG['kappa_rules'][case.split('__')[1]])
            if not hasattr(state,'phases'):state.phases={}
            if case not in state.phases:
                ph,om,diag=zmod.phase_and_source(case,xi,z,src,torque)
                if diag['max_source_10d_fit_error']>1e-6:raise RuntimeError('EXTERNAL_PHASE_INCONSISTENT')
                state.phases[case]=(ph,om)
            ph,omega=state.phases[case];phase=float(ph(t))
            rhs=tangent.rhs_material_xi(zv,phase,omega,kappa,params,torque)
            A=tangent.jacobian_11d(zv,phase,omega,kappa,params,torque)
            J=tangent.config_jacobian(zv,mx)
            DV=tangent.physical_velocity_jacobian(zv,mx)
            s=float(rhs[10]);u=J@rhs;V=u/s
            DQ=s*DV+np.outer(V,(E@A).ravel())
            L=d.lift_at(zv,phase,omega,kappa,params,torque,tangent,p['bgeom'],p['vgeom'],'cartesian')
            U,S,Vh=np.linalg.svd(np.vstack([J,E]),full_matrices=True)
            N=Vh[6:].T
            if S[-1]<1e-9 or N.shape!=(11,5) or np.linalg.norm(J@N)+np.linalg.norm(E@N)>1e-8:
                raise RuntimeError('VERTICAL_FIVE_DIMENSION_RANK')
            if np.linalg.norm(J@L-np.eye(5))+np.linalg.norm(E@L)>1e-8:raise RuntimeError('CARTESIAN_LIFT_FAILURE')
            if np.max(np.abs(A[:,10]))>1e-10:raise RuntimeError('CLOCK_EXPLICIT_FEEDBACK_NOT_SUPPORTED')
            if t<CFG['xi_start']-1e-9 or t>CFG['xi_end']+1e-9:raise RuntimeError('FORMAL_CONTINUATION_EXCLUDED')
            sdict=dict(z=zv,q=q_from_z(zv,mx),A=A,J=J,DQ=DQ,L=L,N=N,u=u,s=s,phase=phase,omega=omega,kappa=kappa)
            center_cache[(case,round(t,10))]=sdict
            return sdict
        a0=state(case0,t0)
        base0=(E@a0['A']@a0['L']).ravel()
        anchor_H=symmetric_hessian_to_cancel(a0['u'],base0)
        if np.linalg.norm(anchor_H@a0['u']+base0)>1e-9:raise RuntimeError('ADVERSARIAL_ANCHOR_CONSTRUCTION')
        if not np.allclose(anchor_q,a0['q'],atol=1e-10):raise RuntimeError('GLOBAL_ANCHOR_MISMATCH')
        for case in cases:
            nodes=times[case][:1] if smoke else times[case]
            for j,t in enumerate(nodes):
                st=state(case,t)
                z=st['z'];q=st['q'];A=st['A'];J=st['J'];DQ=st['DQ'];L=st['L'];N=st['N'];u=st['u'];s=st['s']
                b0=float(np.linalg.norm(E@A@L));min_b=min(min_b,b0);min_s=min(min_s,s)
                if b0<1 or np.linalg.norm(E@A@N)>1e-8:raise RuntimeError('F_ORIGINAL_OBSTRUCTION_FAILED')
                for family in CFG['regular_families'][:2] if smoke else CFG['regular_families']:
                    for eps in CFG['epsilons'][:2] if smoke else CFG['epsilons']:
                        val,grad,H=regular(family,eps,q,anchor_q)
                        info=evaluate(A,J,DQ,L,N,u,s,grad,H)
                        max_cov=max(max_cov,info['covariance_defect'])
                        if info['covariance_defect']>1e-8:raise RuntimeError('CLOCK_COORDINATE_COVARIANCE_FAIL')
                        if info['grad_norm']>eps*(1+1e-8) or info['hessian_norm']>eps*(1+1e-8):
                            raise RuntimeError('NONUNIFORM_C2_REGULAR_FAMILY '+family)
                        if info['clock_rate']<=0:raise RuntimeError('NONMONOTONE_REGULAR_CLOCK '+case)
                        if s-eps*float(np.linalg.norm(u))<=0:raise RuntimeError('UNIFORM_MONOTONE_LOWER_MARGINS')
                        # A check against historic h-r1 corrected affine selection rows.
                        if family in ('affine_q1','affine_q5'):
                            direction=1 if family=='affine_q1' else 5
                            ref=old_lookup[(case,round(t,9),direction,1,round(eps,9))]
                            dr=abs(info['source_norm']-float(ref['corrected_xi_source_norm']))
                            dc=abs(info['control_norm']-float(ref['corrected_xi_control_norm']))
                            max_parent_replay=max(max_parent_replay,dr,dc)
                            if max(dr,dc)>2e-7:raise RuntimeError('HR1_AFFINE_REPLAY_FAILED')
                        regular_rows.append(dict(case=case,xi=t,family=family,epsilon=eps,f_value=val,
                           grad_norm=info['grad_norm'],hessian_operator_norm=info['hessian_norm'],
                           baseline_source_norm=b0,clock_rate=info['clock_rate'],
                           monotonic_sufficient_margin=s-eps*float(np.linalg.norm(u)),
                           source_norm=info['source_norm'],vertical_control_norm=info['control_norm'],
                           rank=info['rank'],minimum_correction_norm=info['minimum_correction_norm'],
                           epsilon_times_minimum_correction=(eps*info['minimum_correction_norm'] if info['minimum_correction_norm'] is not None else None),
                           cancellation_residual=info['cancellation_residual'],covariance_defect=info['covariance_defect'],
                           C2_uniform_bound_verified=True,domain='physical_window_nodes_only'))
                        if not smoke:
                            for cap in CFG['correction_caps']:
                                bound=info['conservative_cap_bound'](cap)
                                residual=info['exact_cap_residual'](cap)
                                if residual+1e-8<bound:raise RuntimeError('RIGOROUS_BOUND_VIOLATION')
                                caps.append(dict(case=case,xi=t,family=family,epsilon=eps,cap=cap,
                                    exact_best_residual=residual,conservative_lower_bound=bound,
                                    lower_bound_slack=residual-bound,exact_zero_under_cap=residual<=1e-10,
                                    nominal_global_C2_envelope=eps,domain='physical_window_nodes_only'))
                if not smoke:
                    for family in CFG['high_frequency_families']:
                        for eps in CFG['high_frequency_epsilons']:
                            f,a,H=chirp(family,eps,q,anchor_q)
                            info=evaluate(A,J,DQ,L,N,u,s,a,H)
                            if info['covariance_defect']>1e-8:raise RuntimeError('CHIRP_COVARIANCE')
                            nonuniform.append(dict(case=case,xi=t,family=family,epsilon=eps,
                                f_value=f,grad_norm=info['grad_norm'],hessian_operator_norm=info['hessian_norm'],
                                clock_rate=info['clock_rate'],source_norm=info['source_norm'],
                                vertical_control_norm=info['control_norm'],minimum_correction_norm=info['minimum_correction_norm'],
                                nonuniform_second_derivative=True,domain='counterfactual_physical_nodes'))
                    for width in CFG['adversarial_bump_widths']:
                        f,a,H=gaussian_curvature_bump(q,anchor_q,anchor_H,width)
                        info=evaluate(A,J,DQ,L,N,u,s,a,H)
                        if info['covariance_defect']>1e-8:raise RuntimeError('BUMP_COVARIANCE')
                        bumps.append(dict(case=case,xi=t,width=width,f_value=f,
                           grad_norm=info['grad_norm'],hessian_operator_norm=info['hessian_norm'],
                           analytic_global_grad_bound=2*float(np.linalg.norm(anchor_H,ord=2))*width,
                           source_norm=info['source_norm'],vertical_control_norm=info['control_norm'],
                           clock_rate=info['clock_rate'],baseline_source_norm=b0,
                           constructed_on_single_physical_anchor=True,nonuniform_C2_curvature=True,
                           domain='counterfactual_physical_nodes'))
                # Independent FD of D_z dot tau, several cases per case; epsilon deliberately nonzero.
                if j<1:
                    fams=[('affine_q1',0.03),('sin_q1_k2',0.03),('rational_q5',0.03),('cross_sine_q1_q5',0.03)]
                    if not smoke:fams+=[('chirp_q1',0.03),('gaussian_curvature_bump',0.02)]
                    for fam,scale in fams:
                        if fam=='gaussian_curvature_bump':
                            fn=lambda qq:gaussian_curvature_bump(qq,anchor_q,anchor_H,scale)
                        elif fam=='chirp_q1':fn=lambda qq:chirp(fam,scale,qq,anchor_q)
                        else:fn=lambda qq:regular(fam,scale,qq,anchor_q)
                        _,aa,HH=fn(q)
                        analytic=E@A+aa.reshape(1,5)@DQ+u.reshape(1,5)@HH@J
                        er=[]
                        for hh in CFG['finite_diff_steps']:
                            fd=direct_clock_fd(tangent,z,st['phase'],st['omega'],st['kappa'],params,torque,mx,fn,hh)
                            er.append(float(np.linalg.norm(fd-analytic.ravel())))
                        max_fd=max(max_fd,*er)
                        if max(er)>4e-4:raise RuntimeError('INDEPENDENT_FD_NONLINEAR_CLOCK_FAILED '+fam+str(er))
                        fd_rows.append(dict(case=case,xi=t,family=fam,epsilon_or_width=scale,
                            fd_step_1e5=er[0],fd_step_3e6=er[1],domain='independent_local_derivative'))
            print('V1854I_CASE',case,'nodes',len(nodes),flush=True)
            case_summary.append(dict(case=case,nodes=len(nodes),minimum_baseline_source=min(float(r['baseline_source_norm']) for r in regular_rows if r['case']==case),
                minimum_uniform_monotonic_margin=min(float(r['monotonic_sufficient_margin']) for r in regular_rows if r['case']==case),
                maximum_covariance_defect=max(float(r['covariance_defect']) for r in regular_rows if r['case']==case),domain='physical_window_nodes_only'))
        if smoke:
            if len(regular_rows)!=4 or len(fd_rows)!=4:raise RuntimeError('SMOKE_CARDINALITY')
            print('V1854I_AUTHENTIC_SMOKE_PASS',len(regular_rows),'regular',len(fd_rows),'independent_fd',flush=True)
            return
        Ncases=CFG['n_cases'];nnode=Ncases*CFG['n_nodes_per_case'];
        expected=[nnode*len(CFG['regular_families'])*len(CFG['epsilons']),
            nnode*len(CFG['regular_families'])*len(CFG['epsilons'])*len(CFG['correction_caps']),
            nnode*len(CFG['high_frequency_families'])*len(CFG['high_frequency_epsilons']),
            nnode*len(CFG['adversarial_bump_widths']),Ncases*6,Ncases]
        got=list(map(len,[regular_rows,caps,nonuniform,bumps,fd_rows,case_summary]))
        if got!=expected:raise RuntimeError('FULL_OUTPUT_CARDINALITY '+str((got,expected)))
        ref=[r for r in bumps if r['case']==case0 and abs(r['xi']-t0)<1e-9]
        if len(ref)!=3 or max(abs(r['source_norm']) for r in ref)>1e-9 or max(abs(r['vertical_control_norm']) for r in ref)>1e-9:
            raise RuntimeError('LOCAL_CURVATURE_ADVERSARY_NOT_CERTIFIED')
        OUT.mkdir(exist_ok=True)
        for nm,rows in [('physical_window_uniform_C2_clock_families.csv',regular_rows),
                         ('physical_window_uniform_C2_bounded_residuals.csv',caps),
                         ('physical_window_nonuniform_chirp_counterfactual.csv',nonuniform),
                         ('physical_window_localized_curvature_counterexample.csv',bumps),
                         ('physical_window_independent_nonlinear_clock_fd.csv',fd_rows),
                         ('physical_window_case_summary.csv',case_summary)]:write_csv(nm,rows)
        small=CFG['epsilons'][-1]
        small_rows=[r for r in regular_rows if r['epsilon']==small]
        for r in small_rows:
            if r['source_norm']<0.5*r['baseline_source_norm']:
                raise RuntimeError('C2_SMALL_SOURCE_NOT_PERSISTENT')
        summary={
           'version':'Q550-v18.54i',
           'decision':'UNIFORMLY_C2_SMALL_CLOCKS_PRESERVE_BOUNDED_VERTICAL_OBSTRUCTION__C1_ONLY_CURVATURE_ESCAPE_IS_NOT_REGULAR__NO_UNIQUE_MATERIAL_CLOCK',
           'parent_r1_zip_sha256':CFG['parent_r1_sha256'],
           'n_cases':6,'n_physical_nodes':108,'n_regular_family_rows':len(regular_rows),
           'n_regular_bounded_cap_rows':len(caps),'n_nonuniform_chirp_rows':len(nonuniform),
           'n_localized_curvature_rows':len(bumps),'n_independent_fd_rows':len(fd_rows),
           'n_new_nonlinear_ivps':0,'n_new_linear_jacobi_ivps':0,
           'min_baseline_source':min_b,'minimum_original_clock_rate':min_s,
           'minimum_regular_monotonic_sufficient_margin':min(r['monotonic_sufficient_margin'] for r in regular_rows),
           'max_coordinate_covariance_defect':max_cov,
           'max_independent_nonlinear_gradient_fd':max_fd,
           'max_h_r1_affine_replay_difference':max_parent_replay,
           'minimum_regular_source_at_smallest_epsilon':min(r['source_norm'] for r in small_rows),
           'minimum_bounded_residual_at_smallest_epsilon_cap_1000':min(r['exact_best_residual'] for r in caps if r['epsilon']==small and r['cap']==1000),
           'anchor_case':case0,'anchor_xi':t0,'anchor_q':anchor_q.tolist(),
           'anchor_curvature_H_fro':float(np.linalg.norm(anchor_H)),
           'anchor_curvature_counterexample_max_source_residual':max(r['source_norm'] for r in ref),
           'anchor_curvature_counterexample_max_control':max(r['vertical_control_norm'] for r in ref),
           'ancestor':p['ancestor'],
           'limitations':[
             'Sampled-node bounds are not certified interval enclosures between nodes; the algebraic inequality holds at each state where its hypotheses hold.',
             'Uniform C2-small means global bounded gradient and Hessian of the user-defined f family; it is not an inference of a unique physical clock.',
             'Bounded correction uses the Euclidean Frobenius norm on the declared 5x5 vertical-control matrix.',
             'Curvature-engineered Gaussian bump is a constructed counterexample localized at one physical node; its gradient vanishes there but its Hessian does not tend to zero.',
             'Chirped clocks are C1-small but not uniformly C2-small; they are counterfactual diagnostics, not identified physical time observables.',
             'The external forcing phase is frozen in state variations as in authenticated parent; physical 11D trajectories are interpolated.',
             'No Jacobi or nonlinear IVPs are integrated in this audit; finite-horizon limits were already reconciled in parent h-r1.',
             'No global monotonicity certificate off the observed physical trajectories and no physical/material unique-clock certificate are claimed.'
           ]}
        (OUT/'report.json').write_text(json.dumps(native(summary),indent=2,allow_nan=False)+'\n')
        from plot_i import plot
        plot(regular_rows,caps,nonuniform,bumps,OUT)
        report=['# Q550 — v18.54i: Uniformly Regular Clock Rephasing & Bounded-Vertical-Selection Obstruction Audit','',
           '**Decision:** `'+summary['decision']+'`','',
           '## Algebraic identity','',
           'For tau=Theta+f(q), source S=(E A + (grad f)^T DQ + u^T Hess(f) J)L_f; control g=(grad f)^T DQ N.',
           'L_f is adapted so J L_f=I, d(tau)L_f=0, and J N=E N=0.',
           'For a uniform bound ||grad f|| <= eps, ||Hess f|| <= eps and cap ||K||F <= M:',
           '||S+gK||F >= max(0, ||EA L0|| - eps [||DQ L0||op + ||u|| + M ||DQ N||op]) for the authenticated xi model.',
           'This is a pointwise, norm-dependent inequality, not an independent physical law.','',
           '## Data','',
           f"- Authenticated physical nodes: 108, regular clock checks: {len(regular_rows)}, bounded cap checks: {len(caps)}.",
           f"- Minimum baseline source: {min_b:.9g}; minimum baseline clock rate: {min_s:.9g}.",
           f"- Maximum nonlinear gradient FD error: {max_fd:.3e}; covariance defect: {max_cov:.3e}.",
           f"- Maximum v18.54h-r1 affine-source replay discrepancy: {max_parent_replay:.3e}.",
           '## Counterexamples','',
           'Chirped f_epsilon=epsilon^2 sin((q_i-anchor_i)/epsilon) is C1-small but has O(1) Hessian.',
           'A localized Gaussian quadratic bump is constructed from the genuine clock source at one anchor. At that node grad f=0, Hess f nonzero, clock source cancels locally with zero vertical K.',
           'This counterexample DOES NOT furnish a uniformly C2-small family, material clock selection, or global cancellation.','',
           '## Limits','',*['- '+x for x in summary['limitations']],'']
        (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(report))
        print('V1854I_FULL_AUDIT_PASS',len(regular_rows),len(caps),len(nonuniform),len(bumps),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--require-parent',action='store_true');args=ap.parse_args()
    run(smoke=args.smoke)
