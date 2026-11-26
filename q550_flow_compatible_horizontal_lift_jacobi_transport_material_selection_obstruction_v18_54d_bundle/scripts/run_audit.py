#!/usr/bin/env python3
"""Q550 v18.54d — Jacobi flow compatibility of declared 5D->11D lifts.

Authenticated Q550 trajectories only; the variational equation is integrated
along archived trajectories. No nonlinear physical 11D re-integration.
The external forcing phase is reconstructed and fixed in state variations.
"""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,io,json,shutil,sys,tempfile,zipfile
from pathlib import Path
from contextlib import ExitStack
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import expm
from flow_geometry import (LIFT_NAMES,lift_at,local_defect,finite_defect,
      jacobi_propagator,frozen_midpoint_variational,coordinate_covariance_test)

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
OUT=ROOT/'results';OUT.mkdir(parents=True,exist_ok=True)

def hash_stream(stream):
    h=hashlib.sha256()
    for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def stage_parent(stack):
    parent=ROOT/'inputs'/CFG['parent_c_filename']
    if not parent.is_file():raise RuntimeError('V1854C_PARENT_MISSING')
    with parent.open('rb') as f: sha=hash_stream(f)
    if sha!=CFG['parent_c_sha256']:raise RuntimeError('V1854C_PARENT_HASH_MISMATCH')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_v1854d_c_')))
    with zipfile.ZipFile(parent) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('V1854C_PARENT_CRC_FAILURE '+bad)
        roots={s.split('/')[0] for s in z.namelist() if '/' in s}
        if len(roots)!=1:raise RuntimeError('V1854C_PARENT_ROOT_INVALID')
        pref=next(iter(roots))+'/'
        counts={}
        for man in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            record=json.loads(z.read(pref+man))['files']
            for name,expected in record.items():
                with z.open(pref+name) as f:actual=hash_stream(f)
                if expected!=actual:raise RuntimeError('PARENT_MANIFEST_BREACH '+name)
            counts[man]=len(record)
        report=json.loads(z.read(pref+'results/report.json'))
        if report.get('n_cases')!=6 or report.get('n_nodes')!=366 or report.get('n_lift_rows')!=2196:
            raise RuntimeError('V1854C_PARENT_RESULTS_INCOMPLETE')
        for rel in ('inputs_config.json','scripts/run_audit.py','scripts/variational_geometry.py',
                    'inputs/v18_54b_authenticated_server_sendback.zip'):
            dest=temp/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            with z.open(pref+rel) as source,dest.open('wb') as target:
                shutil.copyfileobj(source,target,1024*1024)
        parent_matrices={}
        with np.load(io.BytesIO(z.read(pref+'results/variational_lift_generators_5d.npz')),
                     allow_pickle=False) as mat:
            parent_matrices={k:np.array(mat[k]) for k in mat.files}
    sys.path.insert(0,str(temp/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_v1854d_parent_c',temp/'scripts/run_audit.py')
    c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
    zmod,torq,tsource,traces,prev,b,geom,brows,ancestor=c.stage_parent(stack)
    from types import SimpleNamespace
    bgeom=SimpleNamespace(kinetic_sasaki=geom[0],family_lift=geom[1],
        frame_data=geom[2],b0=geom[3],physical_kinematic_connection=geom[4])
    import variational_geometry as vgeom
    print('AUTHENTIC_V1854C_B_A_Z_Y_X_W_V_U_T_PARENT_PASS',counts,flush=True)
    return zmod,torq,tsource,traces,bgeom,vgeom,parent_matrices,dict(parent_c=counts,**ancestor)

def write_csv(path,rows):
    if not rows:raise RuntimeError('EMPTY_TABLE '+str(path))
    cols=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def fnum(x):return float(x)

def run(smoke=False):
    with ExitStack() as stack:
        zmod,torq,tangent,traces,bgeom,vgeom,pmat,ancestry=stage_parent(stack)
        mx=float(zmod.CFG['parameters']['m_x']);p=zmod.CFG['parameters']
        tags=['original__shared'] if smoke else sorted(traces)
        local_rows=[]; finite_rows=[];summary=[];numeric=[];replay=[];sample={}
        all_local=[]; all_finite=[]; max_parent=0.; max_gauge=0.; max_projection=0.;max_solve=0.
        for tag in tags:
            xi,z,C,g=traces[tag]
            xi=np.asarray(xi,float);z=np.asarray(z,float)
            if z.shape!=(8961,11):raise RuntimeError('HISTORICAL_11D_TRACE_SHAPE_MISMATCH')
            rule=tag.split('__')[1];kappa=float(zmod.CFG['kappa_rules'][rule])
            phase,omega,phase_diag=zmod.phase_and_source(tag,xi,z,g,torq)
            if phase_diag['max_source_10d_fit_error']>1e-6:raise RuntimeError('RECONSTRUCTED_PHASE_BREACH')
            zinterp=CubicSpline(xi,z,axis=0,extrapolate=False)
            if smoke:
                times=np.linspace(xi[0]+.25,xi[-1]-.25-.07,CFG['smoke_nodes'])
            else:
                times=np.asarray(pmat[tag+'__times'],float)
                if times.shape!=(61,):raise RuntimeError('PARENT_54C_TIME_GRID_CHANGED')
            this_C=[];this_cases=[];this_models=[]
            for jj,t in enumerate(times):
                zz=np.asarray(zinterp(t),float);ph=float(phase(t));phase_rate=float(phase.derivative()(t))
                fmodel=tangent.rhs_material_xi(zz,ph,omega,kappa,p,torq)
                ztrace=np.asarray(zinterp.derivative()(t),float)
                residual=float(np.linalg.norm(ztrace-fmodel))
                numeric.append(dict(case=tag,xi=float(t),trace_model_tangent_residual=residual,
                   trace_model_tangent_residual_relative=residual/max(1.,float(np.linalg.norm(fmodel))),
                   reconstructed_phase_rate=phase_rate))
                Cnode=[]
                for idx,name in enumerate(LIFT_NAMES):
                    a=local_defect(zz,ph,phase_rate,omega,kappa,p,torq,tangent,bgeom,vgeom,
                        name,CFG['derivative_eps'],ztrace_derivative=ztrace)
                    if a['constraint_defect']>CFG['max_lift_identity_defect'] or \
                       a['config_vertical_error']>CFG['max_local_vertical_projection_error']:
                        raise RuntimeError('LOCAL_HORIZONTAL_CONSTRAINT_BREACH '+tag+' '+name)
                    b0=bgeom.b0(zz,omega,mx,tangent,a['L'],torq.embed(zz[None,:10],mx)[1][0])
                    if not smoke:
                        old=pmat[tag+'__B0_lift'][jj,idx]
                        delta=float(np.linalg.norm(b0-old));max_parent=max(max_parent,delta)
                        if delta>CFG['max_parent_replay_b0_difference']:
                            raise RuntimeError('PARENT_54C_SPIN_TENSOR_BREACH '+tag+' '+name)
                    local_rows.append(dict(case=tag,xi=float(t),lift=name,
                        C_model_fro=a['total_fro'],C_trace_conditioned_fro=a['trace_conditioned_fro'],
                        C_model_trace_difference=a['model_trace_local_difference'],
                        C_phase_obstruction=a['phase_obstruction'],
                        C_velocity_obstruction=a['velocity_defect_fro'],
                        trace_model_dynamics_residual=residual,
                        right_inverse_error=a['constraint_defect'],
                        vertical_projection_error=a['config_vertical_error']))
                    Cnode.append(a['Ctrace'])
                this_C.append(Cnode)
            all_local.extend(this_C)
            if not smoke:
                sample[tag+'__local_times']=times
                sample[tag+'__local_Ctrace']=np.asarray(this_C)
                sample[tag+'__lift_order']=np.array(LIFT_NAMES)
            hs=CFG['smoke_horizons_xi'] if smoke else CFG['horizons_xi']
            fntimes=np.linspace(times[0]+.001,times[-1]-.07,CFG['finite_nodes_smoke'] if smoke else CFG['finite_nodes_per_case'])
            case_finite=[];case_mats=[]
            for t in fntimes:
                z0=np.asarray(zinterp(t));phase0=float(phase(t))
                L0={name:lift_at(z0,phase0,omega,kappa,p,torq,tangent,bgeom,vgeom,name) for name in LIFT_NAMES}
                loc={name:local_defect(z0,phase0,float(phase.derivative()(t)),omega,kappa,p,torq,tangent,bgeom,vgeom,
                    name,CFG['derivative_eps'],ztrace_derivative=np.asarray(zinterp.derivative()(t)))
                    for name in LIFT_NAMES}
                for h in hs:
                    z1=np.asarray(zinterp(t+h));phase1=float(phase(t+h))
                    J1=tangent.config_jacobian(z1,mx);D1=tangent.physical_velocity_jacobian(z1,mx)
                    Phi,st=jacobi_propagator(zinterp,phase,omega,kappa,p,torq,tangent,float(t),float(h),
                        CFG['jacobi_rtol'],CFG['jacobi_atol'])
                    Phi_frozen=frozen_midpoint_variational(zinterp,phase,omega,kappa,p,torq,tangent,float(t),float(h))
                    frozen_difference=float(np.linalg.norm(Phi-Phi_frozen))
                    if not np.all(np.isfinite(Phi)):raise RuntimeError('NONFINITE_JACOBI_PROPAGATOR')
                    for name in LIFT_NAMES:
                        L1=lift_at(z1,phase1,omega,kappa,p,torq,tangent,bgeom,vgeom,name)
                        a=finite_defect(Phi,J1,L0[name],L1,D1)
                        if a['config_defect']>CFG['max_finite_vertical_projection_error'] or \
                           a['flow_right_inverse_defect']>CFG['max_flow_induced_right_inverse_defect']:
                            raise RuntimeError('JACOBI_HORIZONTAL_CONSTRAINT_BREACH')
                        l=loc[name]
                        mismatch=float(np.linalg.norm(a['delta']/h-l['Ctrace']))
                        row=dict(case=tag,xi=float(t),h=float(h),lift=name,
                            jacobi_vertical_fro=a['absolute_defect'],
                            jacobi_vertical_normalized=a['relative_defect'],
                            jacobi_div_h_vs_local_trace=mismatch,
                            jacobi_div_h_vs_model_local=float(np.linalg.norm(a['delta']/h-l['C'])),
                            local_trace_fro=l['trace_conditioned_fro'],
                            flow_induced_phase_constraint_defect=a['passive_phase_obstruction'],
                            flow_lift_selected_distance=a['selected_lift_distance'],
                            phase_vertical_defect=a['phase_defect'],
                            velocity_vertical_defect=a['velocity_defect'],
                            projected_q_condition=a['projected_basis_condition'],
                            proj_configuration_defect=a['config_defect'],
                            projected_lift_identity_defect=a['flow_right_inverse_defect'],
                            jacobi_nfev=st['nfev'],jacobi_steps=st['naccepted'],
                            frozen_midpoint_map_difference=frozen_difference)
                        finite_rows.append(row);case_finite.append(row)
                        if not smoke:
                            case_mats.append(a['delta'])
                        if name=='generalized' and abs(h-hs[-1])<1e-12 and len(replay)<48:
                            from scipy.linalg import expm
                            rr=np.random.default_rng(1854+len(replay));X=rr.standard_normal((11,11));
                            R=expm(.08*(X-X.T))
                            gaugeerr=coordinate_covariance_test(Phi,None,J1,L0[name],L1,R)
                            max_gauge=max(max_gauge,gaugeerr)
                            if gaugeerr>CFG['max_covariance_defect']:raise RuntimeError('PASSIVE_STATE_GAUGE_BREACH')
                            replay.append(dict(case=tag,xi=float(t),h=float(h),covariance_defect=gaugeerr))
            if not smoke:
                sample[tag+'__finite_delta']=np.asarray(case_mats)
                sample[tag+'__finite_times']=fntimes
            for name in LIFT_NAMES:
                ll=[r for r in local_rows if r['case']==tag and r['lift']==name]
                ff=[r for r in case_finite if r['lift']==name]
                hsmall=min(hs)
                small=[r for r in ff if abs(r['h']-hsmall)<1e-14]
                summary.append(dict(case=tag,lift=name,n_local=len(ll),n_finite=len(ff),
                    mean_C_model=float(np.mean([r['C_model_fro'] for r in ll])),
                    mean_C_trace=float(np.mean([r['C_trace_conditioned_fro'] for r in ll])),
                    max_C_phase=float(max(r['C_phase_obstruction'] for r in ll)),
                    mean_flow_vertical_small_h=float(np.mean([r['jacobi_vertical_normalized'] for r in small])),
                    mean_delta_over_h_mismatch_small=float(np.mean([r['jacobi_div_h_vs_local_trace'] for r in small])),
                    max_flow_phase_small_h=float(max(r['flow_induced_phase_constraint_defect'] for r in small)),
                    max_q_condition=float(max(r['projected_q_condition'] for r in ff)),
                    min_vertical_small_h=float(min(r['jacobi_vertical_normalized'] for r in small))))
            print('V1854D_CASE',tag,'local',len(times)*len(LIFT_NAMES),'finite',len(case_finite),
                  'min_C_model',f'{min(r["mean_C_model"] for r in summary[-6:]):.6g}',
                  'max_trace_resid',f'{max(r["trace_model_tangent_residual"] for r in numeric if r["case"]==tag):.4g}',flush=True)
        if smoke:
            print('AUTHENTIC_V1854D_SMOKE_PASS','local',len(local_rows),'finite',len(finite_rows),flush=True)
            return
        if len(local_rows)!=6*61*6 or len(finite_rows)!=6*CFG['finite_nodes_per_case']*4*6:
            raise RuntimeError('UNEXPECTED_OUTPUT_ROW_COUNT')
        write_csv(OUT/'flow_local_horizontal_defects.csv',local_rows)
        write_csv(OUT/'flow_finite_horizon_jacobi_defects.csv',finite_rows)
        write_csv(OUT/'flow_case_lift_summary.csv',summary)
        write_csv(OUT/'flow_model_trace_consistency.csv',numeric)
        write_csv(OUT/'flow_passive_covariance.csv',replay)
        np.savez_compressed(OUT/'flow_horizontal_matrices_11d.npz',**sample)
        rep=dict(version='Q550-v18.54d',n_cases=6,n_local_rows=len(local_rows),
            n_finite_rows=len(finite_rows),n_new_nonlinear_11d_ivps=0,
            n_jacobi_linear_ivps=6*CFG['finite_nodes_per_case']*4,
            parent_54c_replay_max_spin_error=max_parent,
            max_gauge_defect=max_gauge,
            max_trace_model_dynamics_residual=max(r['trace_model_dynamics_residual'] for r in numeric),
            max_local_model_trace_defect=max(r['C_model_trace_difference'] for r in local_rows),
            min_local_model_C=min(r['mean_C_model'] for r in summary),
            max_local_model_C=max(r['mean_C_model'] for r in summary),
            max_flow_phase_obstruction=max(r['flow_induced_phase_constraint_defect'] for r in finite_rows),
            max_projected_q_condition=max(r['max_q_condition'] for r in summary),
            decision='TRACE_CONDITIONED_JACOBI_FLOW_COMPATIBILITY_DIAGNOSTIC__INITIAL_LIFT_DEPENDENCE__NO_UNIQUE_MATERIAL_CONNECTION',
            parent=ancestry,
            limitations=[
              'The Jacobi propagator is integrated along authenticated *interpolated* Q550 trajectories; the model and interpolated tangent mismatch is reported explicitly.',
              'The external forcing phase is reconstructed from archived 10D source and is frozen under state variations.',
              'Flow-induced lifts are compatible by definition but depend on the chosen initial horizontal plane and may violate the passive material-clock convention.',
              'The norm of a vertical defect depends on the declared 11D coordinates and lift choice; it is not an invariant material torsion.',
              'All near-return windows beyond xi=25.6 are in the formal clock continuation, not independent observations.',
              'No full physical state closure, unique material lift, or holonomy certificate is claimed.'
            ])
        (OUT/'report.json').write_text(json.dumps(rep,indent=2,allow_nan=False)+'\n',encoding='utf8')
        with (OUT/'SCIENTIFIC_REPORT_SERVER.md').open('w',encoding='utf8') as f:
            f.write('# Q550 v18.54d — Flow-Compatible Horizontal Lifts and Jacobi Transport\n\n')
            f.write('**'+rep['decision']+'**\n\n')
            f.write(f"Authenticated local nodes: {rep['n_local_rows']}; finite defect rows: {rep['n_finite_rows']}; independent Jacobi linear IVPs: {rep['n_jacobi_linear_ivps']}. No new nonlinear physical 11D IVPs.\n\n")
            f.write('The vertical defect tests whether a selected local lift is preserved by the linearized flow. The flow-induced lift is an exact right inverse at the final time, but is conditional on the initial lift.\n\n')
            f.write(f"Max model/trace state-derivative mismatch: {rep['max_trace_model_dynamics_residual']:.6g}; max local-generator difference: {rep['max_local_model_trace_defect']:.6g}.\n\n")
            f.write('Any sensitivity here is a conditioned diagnostic, not a proof of a unique material horizontal connection.\n')
        from plot_summary import make_plots
        make_plots(summary,finite_rows,OUT)
        print('V1854D',rep['decision'],'LOCAL',len(local_rows),'FINITE',len(finite_rows),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    if args.smoke==args.full:ap.error('specify exactly one of --smoke or --full')
    run(smoke=args.smoke)
