#!/usr/bin/env python3
"""Q550 v18.54e: physical-window covariant Jacobi / clock / initial-plane audit.

This analyses authenticated source-interpolated 11D Q550 histories, with fresh
linear Jacobi IVPs only. It does NOT integrate the nonlinear physical equations.
All material claims are conditional on the declared initial-lift and kinetic
state-frame choices; near-return continuation beyond xi=25.6 is excluded.
"""
from __future__ import annotations
import argparse,csv,json,sys
from collections import defaultdict
from pathlib import Path
from contextlib import ExitStack
import numpy as np
from scipy.interpolate import CubicSpline
from parent_io import load_d_parent,ROOT,CFG
from window_geometry import E,ECLOCK,frame,weighted_frame,norm,get_candidates,finite_candidate,pareto_mask,gauge_covariance

OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)

def write_csv(name,rows):
    if not rows:raise RuntimeError('EMPTY_DATA '+name)
    columns=list(dict.fromkeys(k for row in rows for k in row))
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=columns)
        writer.writeheader();writer.writerows(rows)

def native_json(v):
    """Reject missing or nonfinite numerical report values, convert numpy scalars."""
    if isinstance(v,np.generic):return native_json(v.item())
    if isinstance(v,np.ndarray):return native_json(v.tolist())
    if isinstance(v,dict):return {str(k):native_json(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [native_json(x) for x in v]
    if isinstance(v,float) and not np.isfinite(v):raise ValueError('NONFINITE_REPORT_VALUE')
    return v

def run(smoke=False):
    with ExitStack() as stack:
        d,zmod,torq,tangent,traces,bgeom,vgeom,pmat,dmat,parent_finite,parent_local,parent_trace,ancestry=load_d_parent(stack)
        model_p=zmod.CFG['parameters'];mx=float(model_p['m_x'])
        tags=['original__shared'] if smoke else sorted(traces)
        hs=[min(CFG['horizons_xi'])] if smoke else CFG['horizons_xi']
        nt=2 if smoke else int(CFG['initial_plane_nodes_per_case'])
        lo=float(CFG['physical_xi_start']);hi=float(CFG['physical_xi_end'])
        alpha=CFG['family_alpha'];families=CFG['families']
        metrics=[(1.,1.)]+[tuple(v) for v in CFG['alternative_metrics']]
        all_candidates=[];all_frontier=[];all_metrics=[];all_local=[];all_gauge=[];all_summary=[]
        all_trace=[];all_replay=[];matrices={};n_ivps=0
        for tag in tags:
            xi,z,C,g=traces[tag];xi=np.asarray(xi,float);z=np.asarray(z,float)
            if z.shape!=(8961,11):raise RuntimeError('UNEXPECTED_PHYSICAL_TRACE_SHAPE')
            rule=tag.split('__')[1];kappa=float(zmod.CFG['kappa_rules'][rule])
            phase,omega,pdiag=zmod.phase_and_source(tag,xi,z,g,torq)
            if pdiag['max_source_10d_fit_error']>1e-6:
                raise RuntimeError('EXTERNAL_PHASE_RECONSTRUCTION_BREACH')
            zinterp=CubicSpline(xi,z,axis=0,extrapolate=False)
            # Local diagnostic: reuse the *authenticated* v18.54d full 11D tensors.
            oldtimes=dmat[tag+'__local_times'];cold=dmat[tag+'__local_Ctrace']
            oldnames=list(dmat[tag+'__lift_order'])
            if oldnames!=list(d.LIFT_NAMES):raise RuntimeError('PARENT_D_LIFT_ORDER_BREACH')
            mask=(oldtimes>=lo-CFG['physical_boundary_tol'])&(oldtimes<=hi+CFG['physical_boundary_tol'])
            phys_times=np.asarray(oldtimes[mask]);idx=np.where(mask)[0]
            if not smoke and not 10<=len(idx)<=30:raise RuntimeError('UNEXPECTED_PHYSICAL_WINDOW_LOCAL_SIZE')
            for j in (idx[:2] if smoke else idx):
                t=float(oldtimes[j]);zz=np.asarray(zinterp(t),float)
                J,D,Et,B=frame(zz,mx,tangent)
                # This is *not* an invariant material metric; it is a declared
                # 5-configuration+5-velocity+1-passive-clock state frame.
                for il,name in enumerate(oldnames):
                    U=np.asarray(cold[j,il],float)
                    gnorm=norm(weighted_frame(B),U)
                    raw=float(np.linalg.norm(U))
                    all_local.append(dict(case=tag,xi=t,lift=name,
                        C_trace_parent_11d_fro=raw,C_physical_frame_fro=gnorm,
                        C_physical_frame_over_raw=gnorm/max(raw,1e-15),
                        C_phase_fro=float(np.linalg.norm(E@U)),
                        domain='physical_window_only'))
                rt=zinterp.derivative()(t)
                ph=float(phase(t))
                fmodel=tangent.rhs_material_xi(zz,ph,omega,kappa,model_p,torq)
                all_trace.append(dict(case=tag,xi=t,
                    norm_model_trace_residual=float(np.linalg.norm(rt-fmodel)),
                    model_trace_relative_residual=float(np.linalg.norm(rt-fmodel)/max(1.,np.linalg.norm(fmodel)))))
            # Explicit open interior: every Jacobi integration must end before the
            # physical cut-off; never reuse a formal-clock interval as physical.
            starts=np.linspace(max(lo,xi[0])+.001,min(hi,xi[-1])-max(hs)-.02,nt)
            if starts[0]<xi[0] or starts[-1]+max(hs)>hi+1e-12:
                raise RuntimeError('PHYSICAL_WINDOW_INTEGRATION_SCOPE_BREACH')
            phis=[];numbers=[];percase=[]
            for it,t0 in enumerate(starts):
                z0=np.asarray(zinterp(t0),float);phase0=float(phase(t0))
                J0,D0,E0,B0=frame(z0,mx,tangent)
                lifts0={name:d.lift_at(z0,phase0,omega,kappa,model_p,torq,tangent,bgeom,vgeom,name)
                        for name in d.LIFT_NAMES}
                for h in hs:
                    t1=float(t0+h)
                    if t1>hi+CFG['physical_boundary_tol']:raise RuntimeError('FORMAL_CLOCK_CONTAMINATION')
                    z1=np.asarray(zinterp(t1),float);phase1=float(phase(t1))
                    J1,D1,E1,B1=frame(z1,mx,tangent)
                    lifts1={name:d.lift_at(z1,phase1,omega,kappa,model_p,torq,tangent,bgeom,vgeom,name)
                            for name in d.LIFT_NAMES}
                    cs=get_candidates(lifts0,lifts1,alpha,families)
                    if len(cs)!=6+len(alpha)*len(families):raise RuntimeError('FAMILY_CARDINALITY_BREACH')
                    for name,(L0,L1) in cs.items():
                        if np.linalg.norm(J0@L0-np.eye(5))>CFG['max_projection_error'] or \
                           np.linalg.norm(J1@L1-np.eye(5))>CFG['max_projection_error']:
                            raise RuntimeError('CANDIDATE_LIFT_NOT_RIGHT_INVERSE '+name)
                        if np.linalg.norm(E@L0)>CFG['max_passive_clock_input_error'] or \
                           np.linalg.norm(E@L1)>CFG['max_passive_clock_input_error']:
                            raise RuntimeError('CANDIDATE_INITIAL_CLOCK_BREACH '+name)
                    Phi,st=d.jacobi_propagator(zinterp,phase,omega,kappa,model_p,torq,tangent,
                        float(t0),float(h),CFG['jacobi_rtol'],CFG['jacobi_atol'])
                    n_ivps+=1;phis.append(Phi);numbers.append((float(t0),float(h),int(st['nfev'])))
                    rows=[];family_ref={}
                    for name,(L0,L1) in cs.items():
                        a=finite_candidate(Phi,J1,B1,L0,L1,h)
                        if max(a['projected_flow_identity'],a['corrected_lift_constraint'],
                               a['projected_selected_identity'])>CFG['max_projection_error']:
                            raise RuntimeError('FLOW_RIGHT_INVERSE_BREACH '+name)
                        if a['corrected_passive_error']>CFG['max_phase_corrected_clock_error']:
                            raise RuntimeError('PHASE_CORRECTION_BREACH '+name)
                        row=dict(case=tag,xi=float(t0),xi_end=t1,h=float(h),candidate=name,
                            family='baseline' if name in d.LIFT_NAMES else name.split('__alpha_')[0],
                            alpha='' if name in d.LIFT_NAMES else float(name.split('__alpha_')[1]),
                            jacobi_rate=a['jacobi_rate'],clock_rate=a['clock_rate'],
                            jacobi_vertical_fro=a['finite_vertical_fro'],
                            euclidean_jacobi_normalized=a['euclidean_jacobi_normalized'],
                            flow_induced_clock=a['clock_amplitude'],
                            passive_clock_after_correction=a['corrected_passive_error'],
                            correction_metric_distance=a['corrected_distance'],
                            flow_q_condition=a['flow_condition'],
                            projected_flow_identity=a['projected_flow_identity'],
                            jacobi_nfev=int(st['nfev']),jacobi_steps=int(st['naccepted']))
                        rows.append(row);all_candidates.append(row)
                        if name=='cartesian':
                            gauge,gauge_norm=gauge_covariance(Phi,J1,L0,L1,B1)
                            all_gauge.append(dict(case=tag,xi=float(t0),h=float(h),
                                covariance_tensor_error=gauge,
                                covariance_metric_norm_error=gauge_norm))
                            if max(gauge,gauge_norm)>CFG['max_covariance_norm_difference']:
                                raise RuntimeError('NONORTHOGONAL_PASSIVE_GAUGE_COVARIANCE_FAIL')
                        # Parent-d first physical starting time & all horizons replay.
                        if it==0 and name=='cartesian' and abs(t0-13.051)<1e-8:
                            match=[r for r in parent_finite if r['case']==tag and r['lift']==name and
                                   abs(float(r['xi'])-t0)<1e-10 and abs(float(r['h'])-h)<1e-12]
                            if len(match)!=1:raise RuntimeError('PARENT_D_PHYSICAL_REPLAY_NODE_MISSING')
                            err=abs(a['euclidean_jacobi_normalized']-float(match[0]['jacobi_vertical_normalized']))
                            if err>CFG['max_parent_finite_metric_difference']:
                                raise RuntimeError('PARENT_D_JACOBI_REPLAY_MISMATCH '+str(err))
                            all_replay.append(dict(case=tag,xi=float(t0),h=float(h),replay_norm_error=err))
                    mask_front=pareto_mask(rows)
                    for ir,r in enumerate(rows):
                        if bool(mask_front[ir]):all_frontier.append(dict(r))
                    best_j=min(rows,key=lambda r:r['jacobi_rate'])
                    best_clock=min(rows,key=lambda r:r['clock_rate'])
                    if len(rows)!=27:raise RuntimeError('CANDIDATE_COUNT_BREACH')
                    for vel,clock_scale in metrics:
                        vals=[]
                        for name,(L0,L1) in cs.items():
                            alt=finite_candidate(Phi,J1,B1,L0,L1,h,(vel,clock_scale))
                            vals.append(dict(candidate=name,jacobi_rate=alt['jacobi_rate'],
                                             clock_rate=alt['clock_rate']))
                        pr=pareto_mask(vals)
                        champ=min(vals,key=lambda r:r['jacobi_rate'])
                        all_metrics.append(dict(case=tag,xi=float(t0),h=float(h),
                            velocity_scale=float(vel),clock_scale=float(clock_scale),
                            n_pareto=int(pr.sum()),
                            best_jacobi_candidate=champ['candidate'],
                            best_jacobi_rate=champ['jacobi_rate'],
                            min_clock_rate=min(v['clock_rate'] for v in vals),
                            n_exact_both=int(sum(v['jacobi_rate']<=CFG['zero_rate_tolerance'] and
                              v['clock_rate']<=CFG['zero_rate_tolerance'] for v in vals))))
                    percase.extend(rows)
            if not smoke:
                matrices[tag+'__finite_xi_h_nfev']=np.array(numbers,float)
                matrices[tag+'__finite_phi_11d']=np.array(phis,float)
                matrices[tag+'__physical_local_times']=phys_times
                matrices[tag+'__physical_local_Ctrace_11d']=cold[mask]
            for name in sorted({r['candidate'] for r in percase}):
                rr=[r for r in percase if r['candidate']==name]
                all_summary.append(dict(case=tag,candidate=name,n_points=len(rr),
                    mean_jacobi_rate=float(np.mean([r['jacobi_rate'] for r in rr])),
                    max_jacobi_rate=max(r['jacobi_rate'] for r in rr),
                    mean_clock_rate=float(np.mean([r['clock_rate'] for r in rr])),
                    max_clock_rate=max(r['clock_rate'] for r in rr),
                    mean_clock_correction=float(np.mean([r['correction_metric_distance'] for r in rr]))))
            print('V1854E_CASE',tag,'physical_nodes',len(phys_times),'finite',len(percase),
                'Jacobi_IVPs',len(phis),'minimal_rate',f'{min(r["jacobi_rate"] for r in percase):.6g}',
                'min_clock_rate',f'{min(r["clock_rate"] for r in percase):.6g}',flush=True)
        if smoke:
            if len(all_candidates)!=2*len(hs)*27:raise RuntimeError('SMOKE_CANDIDATE_COUNT')
            print('AUTHENTIC_V1854E_SMOKE_PASS',len(all_candidates),'candidates',n_ivps,'linear Jacobi IVPs',flush=True)
            return
        if n_ivps!=6*nt*len(hs):raise RuntimeError('JACOBI_IVP_COUNT_BREACH')
        if len(all_candidates)!=6*nt*len(hs)*27:raise RuntimeError('FAMILY_TABLE_COUNT_BREACH')
        if len(all_metrics)!=6*nt*len(hs)*len(metrics):raise RuntimeError('METRIC_TABLE_COUNT_BREACH')
        if len(all_gauge)!=n_ivps or len(all_replay)!=6*len(hs):raise RuntimeError('REPLAY_COUNT_BREACH')
        if len(all_summary)!=6*27 or len(all_trace)*6!=len(all_local):raise RuntimeError('LOCAL_COUNT_BREACH')
        write_csv('physical_window_local_metrics.csv',all_local)
        write_csv('physical_window_model_trace.csv',all_trace)
        write_csv('physical_window_jacobi_candidates.csv',all_candidates)
        write_csv('physical_window_pareto_frontier.csv',all_frontier)
        write_csv('physical_window_metric_sensitivity.csv',all_metrics)
        write_csv('physical_window_initial_plane_summary.csv',all_summary)
        write_csv('physical_window_covariance.csv',all_gauge)
        write_csv('physical_window_parent_d_replay.csv',all_replay)
        np.savez_compressed(OUT/'physical_window_jacobi_matrices.npz',**matrices)
        best_by_case={}
        for tag in tags:
            subset=[r for r in all_summary if r['case']==tag]
            bj=min(subset,key=lambda r:r['mean_jacobi_rate'])
            bc=min(subset,key=lambda r:r['mean_clock_rate'])
            best_by_case[tag]=dict(best_jacobi=dict(candidate=bj['candidate'],mean_rate=bj['mean_jacobi_rate']),
                best_clock=dict(candidate=bc['candidate'],mean_rate=bc['mean_clock_rate']))
        no_exact=sum(int(r['n_exact_both']==0) for r in all_metrics)
        report=dict(version='Q550-v18.54e',scope='xi in [13.05,25.6], endpoint inside physical window',
            n_cases=len(tags),n_physical_local_nodes=len(all_trace),n_local_metric_rows=len(all_local),
            n_finite_jacobi_ivps=n_ivps,n_initial_plane_rows=len(all_candidates),
            n_frontier_rows=len(all_frontier),n_metric_sensitivity_rows=len(all_metrics),
            n_covariance_rows=len(all_gauge),n_parent_d_replay_rows=len(all_replay),
            n_new_nonlinear_physical_ivps=0,physical_xi_end=float(hi),
            max_jacobi_endpoint_xi=max(r['xi_end'] for r in all_candidates),
            max_trace_model_residual=max(r['norm_model_trace_residual'] for r in all_trace),
            max_nonorthogonal_gauge_tensor_error=max(r['covariance_tensor_error'] for r in all_gauge),
            max_parent_d_finite_replay_error=max(r['replay_norm_error'] for r in all_replay),
            max_corrected_passive_clock_error=max(r['passive_clock_after_correction'] for r in all_candidates),
            max_corrected_right_inverse_error=max(r['projected_flow_identity'] for r in all_candidates),
            metric_sensitivity_without_simultaneous_zero=no_exact,
            metric_comparisons_total=len(all_metrics),
            best_by_case=best_by_case,
            decision='PHYSICAL_WINDOW_COVARIANT_JACOBI_AND_PASSIVE_CLOCK_FAMILY_DIAGNOSTIC__PARETO_CONDITIONED__NO_UNIQUE_MATERIAL_SELECTION',
            parent=ancestry,
            limitations=[
              'The genuine physical source window is restricted to xi<=25.6; no formal-clock segment enters any IVP.',
              'All Jacobi IVPs use the authenticated interpolated Q550 source, not a new nonlinear evolution.',
              'The forcing phase is reconstructed from archived source and frozen in the state linearization.',
              'The 5+5+1 kinetic frame is coordinate-covariant under consistent pullback but remains a declared positive metric, not a uniquely selected material metric.',
              'The initial planes form finite, explicitly sampled affine lift families. Absence of a simultaneous zero in that family is NOT a universal obstruction.',
              'A transport-induced plane is Jacobi-invariant by definition but depends on the initial plane and can violate the passive clock constraint.',
              'Projecting out the clock at the endpoint changes the transported plane; it does not produce a unique exact material connection.',
              'Reported Pareto fronts are multiobjective conditioned diagnostics, not selection principles or holonomy certificates.'
            ])
        (OUT/'report.json').write_text(json.dumps(native_json(report),indent=2,allow_nan=False)+'\n',encoding='utf8')
        from plot_summary import plot
        plot(all_local,all_candidates,all_frontier,all_metrics,OUT)
        with (OUT/'SCIENTIFIC_REPORT_SERVER.md').open('w',encoding='utf8') as f:
            f.write('# Q550 v18.54e — Physical-window Jacobi, passive clock and plane-family audit\n\n')
            f.write('**'+report['decision']+'**\n\n')
            f.write(f"Authenticated physical local nodes: {report['n_physical_local_nodes']}; ")
            f.write(f"candidate comparisons: {report['n_initial_plane_rows']}; ")
            f.write(f"Jacobi linear IVPs: {n_ivps}; nonlinear physical IVPs: 0.\n\n")
            f.write(f"Endpoint maximum xi={report['max_jacobi_endpoint_xi']:.7g}<25.6.\n\n")
            f.write(f"Maximum nonorthogonal basis-covariance error={report['max_nonorthogonal_gauge_tensor_error']:.4e}. ")
            f.write(f"Maximum legacy v18.54d short-horizon replay difference={report['max_parent_d_finite_replay_error']:.4e}.\n\n")
            f.write('Pareto fronts depend on the sampled family, kinetic-frame scales, and initial conditions; no unique material connection is inferred.\n\n')
            f.write('Even an exactly flow-induced lift may violate the passive clock; endpoint clock-correction restores a right inverse but changes the transported plane.\n')
        print('V1854E_FULL_PASS',len(all_candidates),'candidate rows',len(all_local),'local rows',
              n_ivps,'Jacobi IVPs',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--smoke',action='store_true');mode.add_argument('--full',action='store_true')
    args=parser.parse_args()
    run(smoke=args.smoke)
