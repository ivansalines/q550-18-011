#!/usr/bin/env python3
"""Q550 v18.54f: conditional instantaneous clock obstruction on all admissible lifts.

Authentic 11D Q550 source, immutable original parent, physical xi<=25.6.
No new nonlinear or Jacobi IVPs. All reported result files are generated from
authenticated source; rank decisions are tolerance-conditioned.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from parent_bridge import load_parent_e,CFG,ROOT
from control_geometry import E,control_data,gauge_test,finite_probe

OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)

def write_csv(name,rows):
    if not rows:raise RuntimeError('EMPTY_TABLE '+name)
    cols=list(dict.fromkeys(k for r in rows for k in r.keys()))
    with (OUT/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols)
        w.writeheader();w.writerows(rows)

def native_json(value):
    if isinstance(value,np.generic):return native_json(value.item())
    if isinstance(value,np.ndarray):return native_json(value.tolist())
    if isinstance(value,dict):return {str(k):native_json(x) for k,x in value.items()}
    if isinstance(value,(tuple,list)):return [native_json(x) for x in value]
    if isinstance(value,float) and not np.isfinite(value):
        raise RuntimeError('NONFINITE_JSON_REPORT')
    return value

def run(smoke=False):
    with ExitStack() as stack:
        parent=load_parent_e(stack)
        d=parent['d'];zmod=parent['zmod'];torq=parent['torque'];tangent=parent['tangent'];
        traces=parent['traces'];bgeom=parent['bgeom'];vgeom=parent['vgeom'];emat=parent['e_matrices']
        p=zmod.CFG['parameters'];mx=float(p['m_x'])
        tags=['original__shared'] if smoke else sorted(traces)
        local_rows=[];lift_rows=[];finite_rows=[];case_rows=[];matrix_data={};gauge_max=0.
        n_finite_maps=0;max_parent_phase_replay=0.;max_right_inverse=0.
        max_trace_residual=0.;ranks=[];sources=[];controls=[]
        for case in tags:
            xi,z,C,g=traces[case];xi=np.asarray(xi,float);z=np.asarray(z,float)
            if len(xi)!=8961 or z.shape!=(8961,11):
                raise RuntimeError('AUTHENTIC_TRACE_DIMENSION_BREACH '+case)
            z_of_xi=CubicSpline(xi,z,axis=0,extrapolate=False)
            rule=case.split('__')[1];kappa=float(zmod.CFG['kappa_rules'][rule])
            phase,omega,phase_diag=zmod.phase_and_source(case,xi,z,g,torq)
            if phase_diag['max_source_10d_fit_error']>1e-6:
                raise RuntimeError('PHASE_RECONSTRUCTION_INVALID '+case)
            times=emat[case+'__physical_local_times']
            if len(times)!=18:raise RuntimeError('PHYSICAL_SAMPLE_COUNT')
            historical_defects=emat[case+'__physical_local_Ctrace_11d']
            if historical_defects.shape!=(18,6,11,5):
                raise RuntimeError('PARENT_PHASE_TENSOR_SHAPE')
            selected=times[:2] if smoke else times
            count0=len(local_rows);count1=len(lift_rows)
            for it,t in enumerate(selected):
                t=float(t)
                if t<CFG['physical_xi_start']-CFG['physical_boundary_tol'] or t>CFG['physical_xi_end']+CFG['physical_boundary_tol']:
                    raise RuntimeError('FORMAL_CLOCK_LOCAL_NODE_EXCLUDED')
                zz=np.asarray(z_of_xi(t),float)
                ph=float(phase(t))
                J=tangent.config_jacobian(zz,mx)
                A=tangent.jacobian_11d(zz,ph,omega,kappa,p,torq)
                fmodel=tangent.rhs_material_xi(zz,ph,omega,kappa,p,torq)
                trace_residual=float(np.linalg.norm(np.asarray(z_of_xi.derivative()(t))-fmodel))
                if trace_residual>CFG['max_trace_model_residual']:
                    raise RuntimeError('SOURCE_MODEL_TRACE_BREACH')
                max_trace_residual=max(max_trace_residual,trace_residual)
                lifts={name:d.lift_at(zz,ph,omega,kappa,p,torq,tangent,bgeom,vgeom,name)
                       for name in d.LIFT_NAMES}
                if len(lifts)!=6:raise RuntimeError('HISTORICAL_LIFT_COUNT')
                dat=control_data(A,J,lifts['cartesian'],CFG['zero_control_absolute_tolerance'],
                                 CFG['zero_control_relative_tolerance'])
                gctrl=dat['g'];N=dat['N'];b0=dat['b']
                if max(dat['kernel_constraint_error'],dat['lift_error'],dat['projector_error'])>CFG['max_constraint_defect']:
                    raise RuntimeError('CLOCK_CONTROL_LINEAR_ALGEBRA_INVALID')
                gout=gauge_test(A,J,lifts['cartesian'],N)
                gauge_max=max(gauge_max,gout)
                if gout>CFG['max_gauge_defect']:raise RuntimeError('CLOCK_CONTROL_NONORTHOGONAL_COVARIANCE_BREACH')
                rank=int(dat['rank']);ranks.append(rank);sources.append(dat['source_norm']);controls.append(dat['control_norm'])
                local_rows.append(dict(case=case,xi=t,n_state=11,n_constraints=6,n_vertical_kernel=5,
                    rank_H=6,rank_clock_vertical=rank,
                    clock_control_singular_value=dat['control_norm'],
                    clock_control_over_EA=float(dat['control_norm']/max(np.linalg.norm(E@A),1e-14)),
                    clock_source_fro=dat['source_norm'],
                    unavoidable_clock_residual=dat['min_corrected_residual'],
                    min_correction_norm='' if not np.isfinite(dat['minimum_correction_norm']) else dat['minimum_correction_norm'],
                    clock_row_in_H_span_error=dat['rowspace_error'],
                    H_min_singular_value=dat['h_smallest_sv'],
                    kernel_null_error=dat['kernel_constraint_error'],
                    clock_projector_norm_error=dat['projector_error'],
                    gauge_covariance_error=gout,
                    coefficient_q_1=float(dat['coeff'][0,0]),coefficient_q_2=float(dat['coeff'][0,1]),
                    coefficient_q_3=float(dat['coeff'][0,2]),coefficient_q_4=float(dat['coeff'][0,3]),
                    coefficient_q_5=float(dat['coeff'][0,4]),coefficient_clock=float(dat['coeff'][0,5]),
                    trace_model_residual=trace_residual,
                    domain='physical_window_only'))
                lift_clock=[]
                for il,name in enumerate(d.LIFT_NAMES):
                    L=lifts[name]
                    identity_error=float(np.linalg.norm(J@L-np.eye(5))+np.linalg.norm(E@L))
                    if identity_error>CFG['max_constraint_defect']:
                        raise RuntimeError('HISTORICAL_LIFT_NOT_CLOCK_ADMISSIBLE '+name)
                    br=E@A@L
                    old=E@historical_defects[it,il]
                    replay=float(np.linalg.norm(old-br))
                    max_parent_phase_replay=max(max_parent_phase_replay,replay)
                    if replay>2e-5:raise RuntimeError('PARENT_E_CLOCK_LOCAL_REPLAY_BREACH '+name)
                    source_difference=float(np.linalg.norm(br-b0))
                    lift_rows.append(dict(case=case,xi=t,lift=name,
                        clock_source_norm=float(np.linalg.norm(br)),
                        clock_source_minus_cartesian_fro=source_difference,
                        parent_E_Ctrace_replay_error=replay,
                        right_inverse_and_clock_error=identity_error,
                        correction_control_rank=rank))
                    lift_clock.append(br)
                if smoke:continue
                matrix_data[case+'__local_xi']=np.asarray(times,float)
                # Record source/control tensors in a physical-output covariant basis.
                # Columns of N are Euclidean-orthonormal in historical 11D coordinates.
                matrix_data.setdefault(case+'__clock_source_rows',[]).append(b0[0])
                matrix_data.setdefault(case+'__clock_control_rows',[]).append(gctrl[0])
                matrix_data.setdefault(case+'__clock_row_coefficients',[]).append(dat['coeff'][0])
            # Independently replay the archived finite Jacobi maps in the physical window.
            fin=emat[case+'__finite_xi_h_nfev']
            Phi_all=emat[case+'__finite_phi_11d']
            for ifin in range(2 if smoke else len(fin)):
                t,h,nfev=[float(x) for x in fin[ifin]]
                if t<CFG['physical_xi_start'] or t+h>CFG['physical_xi_end']+CFG['physical_boundary_tol']:
                    raise RuntimeError('FORMAL_CLOCK_FINITE_MAP_EXCLUDED')
                z0=np.asarray(z_of_xi(t),float);z1=np.asarray(z_of_xi(t+h),float)
                ph0=float(phase(t))
                A0=tangent.jacobian_11d(z0,ph0,omega,kappa,p,torq)
                J0=tangent.config_jacobian(z0,mx);J1=tangent.config_jacobian(z1,mx)
                L0={name:d.lift_at(z0,ph0,omega,kappa,p,torq,tangent,bgeom,vgeom,name) for name in d.LIFT_NAMES}
                dat0=control_data(A0,J0,L0['cartesian'],CFG['zero_control_absolute_tolerance'],
                                  CFG['zero_control_relative_tolerance'])
                rng=np.random.default_rng(185400+ifin)
                K=rng.standard_normal((5,5));K/=np.linalg.norm(K)
                L0['vertical_perturbation']=L0['cartesian']+CFG['finite_probe_vertical_amplitude']*dat0['N']@K
                Phi=Phi_all[ifin]
                n_finite_maps+=1
                for name,L in L0.items():
                    q=finite_probe(Phi,J1,L,A0,h)
                    max_right_inverse=max(max_right_inverse,q['flow_identity_error'])
                    if q['flow_identity_error']>CFG['max_constraint_defect']:
                        raise RuntimeError('FINITE_RIGHT_INVERSE_INVALID')
                    inerr=float(np.linalg.norm(J0@L-np.eye(5))+np.linalg.norm(E@L))
                    if inerr>CFG['max_constraint_defect']:
                        raise RuntimeError('FINITE_INITIAL_LIFT_INVALID')
                    finite_rows.append(dict(case=case,xi=t,xi_end=t+h,h=h,lift=name,
                        clock_rate=q['clock_rate'],local_clock_source_norm=float(np.linalg.norm(q['local_row'])),
                        finite_clock_first_order_error=q['clock_first_order_error'],
                        initial_clock_source_minus_cartesian=float(np.linalg.norm(q['local_row']-dat0['b'])),
                        flow_projected_q_condition=q['projected_condition'],
                        flow_right_inverse_error=q['flow_identity_error'],
                        parent_e_Jacobi_nfev=int(nfev),
                        new_Jacobi_integrations=0,domain='physical_window_only'))
            if not smoke:
                for suffix in ('__clock_source_rows','__clock_control_rows','__clock_row_coefficients'):
                    matrix_data[case+suffix]=np.asarray(matrix_data[case+suffix],float)
            these=local_rows[count0:]
            case_rows.append(dict(case=case,physical_nodes=len(these),
                rank0_nodes=sum(int(r['rank_clock_vertical'])==0 for r in these),
                min_clock_source=min(r['clock_source_fro'] for r in these),
                max_clock_source=max(r['clock_source_fro'] for r in these),
                max_vertical_clock_control=max(r['clock_control_singular_value'] for r in these)))
            print('V1854F_CASE',case,'nodes',len(these),'rank0',case_rows[-1]['rank0_nodes'],
                  'min_source',f"{case_rows[-1]['min_clock_source']:.7g}",
                  'max_control',f"{case_rows[-1]['max_vertical_clock_control']:.3e}",flush=True)
        if smoke:
            if len(local_rows)!=2 or len(lift_rows)!=12 or len(finite_rows)!=14:
                raise RuntimeError('SMOKE_CARDINALITY_INCORRECT')
            print('AUTHENTIC_V1854F_SMOKE_PASS',len(local_rows),'nodes',len(finite_rows),'finite lift checks',flush=True)
            return
        if (len(local_rows),len(lift_rows),len(finite_rows),n_finite_maps)!=(108,648,1176,168):
            raise RuntimeError('FULL_AUDIT_CARDINALITY_BREACH')
        if len(case_rows)!=6:raise RuntimeError('CASES_NOT_SIX')
        for title,rows in [
            ('physical_window_vertical_control_rank.csv',local_rows),
            ('physical_window_six_lift_clock_invariance.csv',lift_rows),
            ('physical_window_finite_clock_jacobi.csv',finite_rows),
            ('physical_window_control_case_summary.csv',case_rows)]:write_csv(title,rows)
        np.savez_compressed(OUT/'physical_window_clock_control_matrices.npz',**matrix_data)
        all_rank_zero=all(rank==0 for rank in ranks)
        all_source_nonzero=min(sources)>CFG['minimum_obstruction_norm']
        conclusion=('PHYSICAL_WINDOW_SAMPLED_RANK_ZERO_VERTICAL_CLOCK_CONTROL__'
           'NONZERO_UNCANCELLABLE_CLOCK_SOURCE__CONDITIONAL_POINTWISE_OBSTRUCTION__'
           'NO_UNIQUE_MATERIAL_CONNECTION') if (all_rank_zero and all_source_nonzero) else \
           'PHYSICAL_WINDOW_CLOCK_CONTROL_RANK_DIAGNOSTIC__NO_UNIVERSAL_OBSTRUCTION_CERTIFICATE'
        def hmeans(h):
            return float(np.mean([r['finite_clock_first_order_error'] for r in finite_rows
                                  if abs(r['h']-h)<1e-10 and r['lift']=='cartesian']))
        hs=sorted(set(float(r['h']) for r in finite_rows))
        report=dict(version='Q550-v18.54f',decision=conclusion,
            n_cases=6,n_physical_local_nodes=len(local_rows),n_historical_lift_checks=len(lift_rows),
            n_finite_clock_lift_checks=len(finite_rows),n_reused_jacobi_maps=n_finite_maps,
            n_new_jacobi_ivps=0,n_new_nonlinear_ivps=0,
            state_dimension=11,configuration_dimension=5,constraint_rank=6,vertical_kernel_dimension=5,
            clock_control_rank_possible=[0,1],n_rank_zero_nodes=sum(rank==0 for rank in ranks),
            n_rank_one_nodes=sum(rank==1 for rank in ranks),
            min_unavoidable_clock_source=float(min(sources)),
            max_unavoidable_clock_source=float(max(sources)),
            max_vertical_control_norm=float(max(controls)),
            max_control_rowspan_residual=float(max(r['clock_row_in_H_span_error'] for r in local_rows)),
            max_nonorthogonal_covariance_error=gauge_max,
            max_parent_e_clock_replay_error=max_parent_phase_replay,
            max_trace_model_residual=max_trace_residual,
            max_finite_right_inverse_error=max_right_inverse,
            finite_first_order_clock_errors_by_h={str(h):hmeans(h) for h in hs},
            local_rank_zero_conditional_obstruction=bool(all_rank_zero and all_source_nonzero),
            parent=parent['ancestor'],
            limitations=[
                'The pointwise rank decision is conditional on explicit numerical thresholds and sampled xi<=25.6 nodes.',
                'The full affine constrained-lift statement is local and conditional on the frozen external driving phase and chosen passive clock coordinate.',
                'Finite-horizon checks replay archived v18.54e Jacobi propagators; no new differential equations are integrated.',
                'The Q550 source trajectory is interpolated; trace-model residuals are measured.',
                'Changing the clock convention or enlarging the state or control space changes the question.',
                'Covariance is checked under consistent passive transformation; no unique state metric or material connection is inferred.',
                'No material torsion, physical closure, or holonomy is certified.'
            ])
        (OUT/'report.json').write_text(json.dumps(native_json(report),indent=2,allow_nan=False)+'\n',encoding='utf8')
        from plot_summary import plot
        plot(local_rows,finite_rows,OUT)
        with (OUT/'SCIENTIFIC_REPORT_SERVER.md').open('w',encoding='utf8') as f:
            f.write('# Q550 v18.54f — Clock-control rank and infinitesimal obstruction\n\n')
            f.write('**'+conclusion+'**\n\n')
            f.write(f"Physical-window nodes: {len(local_rows)}; six-lift checks: {len(lift_rows)}; ")
            f.write(f"reused Jacobi maps: {n_finite_maps}; finite lift checks: {len(finite_rows)}.\n\n")
            f.write(f"Rank-zero clock vertical controls: {report['n_rank_zero_nodes']} / {len(local_rows)}. ")
            f.write(f"Clock source interval: [{min(sources):.9g},{max(sources):.9g}], ")
            f.write(f"maximum vertical control norm: {max(controls):.3e}.\n\n")
            f.write(f"Maximum historical e clock replay discrepancy: {max_parent_phase_replay:.3e}; ")
            f.write(f"maximum covariance defect: {gauge_max:.3e}.\n\n")
            f.write('Conclusion is pointwise and conditional on the declared passive-clock constraint and tangent model; not a universal material selection.\n')
        print('V1854F_FULL_PASS',len(local_rows),'nodes',len(finite_rows),'finite checks',conclusion,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--smoke',action='store_true')
    args=parser.parse_args();run(smoke=args.smoke)
