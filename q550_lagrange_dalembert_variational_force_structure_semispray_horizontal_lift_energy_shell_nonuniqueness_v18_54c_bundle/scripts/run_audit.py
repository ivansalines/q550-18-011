#!/usr/bin/env python3
"""Q550 v18.54c: forced variational structure versus horizontal-lift uniqueness.

Replay of six authenticated nonlinear Q550 trajectories. No new nonlinear IVPs.
External forcing phase is trace-conditioned and held fixed under state variations.
All reported 'selection' statements are conditional on explicit conventions.
"""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,io,json,sys,tempfile,zipfile,shutil
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import expit
from scipy.linalg import expm
from variational_geometry import (physical,numerical_jac_v,numerical_cross_curl,
    semispray_lift,energy_shell_lift,symplectic_vertical_nullity)
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text());OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
T=CFG['thresholds']

def csvwrite(name,rows):
    if not rows:raise RuntimeError('EMPTY_OUTPUT_'+name)
    cols=list(dict.fromkeys(k for r in rows for k in r.keys()))
    with (OUT/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def stage_parent(stack):
    p=ROOT/'inputs'/CFG['parent_b_filename']
    if not p.is_file():raise RuntimeError('V1854B_PARENT_MISSING')
    with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    if sha!=CFG['parent_b_sha256']:raise RuntimeError('V1854B_SHA_MISMATCH')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_v1854c_b_')))
    with zipfile.ZipFile(p) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('V1854B_PARENT_CRC '+bad)
        roots={n.split('/')[0] for n in z.namelist() if '/' in n}
        if len(roots)!=1:raise RuntimeError('V1854B_ROOT_AMBIGUOUS')
        prefix=next(iter(roots))+'/'
        counts={}
        for manifest in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            entries=json.loads(z.read(prefix+manifest))['files']
            for rel,expect in entries.items():
                with z.open(prefix+rel) as f:
                    h=hashlib.sha256()
                    for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
                if h.hexdigest()!=expect:raise RuntimeError('V1854B_MANIFEST_MISMATCH_'+rel)
            counts[manifest]=len(entries)
        rep=json.loads(z.read(prefix+'results/report.json'))
        if rep.get('n_analytic_lift_points')!=3294 or rep.get('n_finite_horizon_rows')!=120:
            raise RuntimeError('V1854B_PARENT_INCOMPLETE')
        needed=['inputs_config.json','scripts/run_audit.py','scripts/lift_geometry.py',
            'inputs/v18_54a_authenticated_server_sendback.zip']
        for rel in needed:
            dest=temp/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            with z.open(prefix+rel) as source,dest.open('wb') as target:
                shutil.copyfileobj(source,target,1024*1024)
        parent_rows=list(csv.DictReader(io.StringIO(z.read(prefix+'results/horizontal_lift_family_summary.csv').decode())))
    sys.path.insert(0,str(temp/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_v1854c_parent_b',temp/'scripts/run_audit.py')
    b=importlib.util.module_from_spec(spec);sys.modules[spec.name]=b;spec.loader.exec_module(b)
    zmod,torq,tsource,traces,prev,anc=b.parent_import(stack)
    from lift_geometry import (kinetic_sasaki,family_lift,frame_data,b0,physical_kinematic_connection)
    print('AUTHENTIC_PARENT_B_A_Z_Y_X_W_V_U_T_PASS',counts,flush=True)
    return zmod,torq,tsource,traces,prev,b, (kinetic_sasaki,family_lift,frame_data,b0,physical_kinematic_connection),parent_rows,dict(parent_b=counts,**anc)

def run(smoke=False):
    with ExitStack() as stack:
        zmod,torq,tsource,traces,prev,b,geom,parent_rows,ancestry=stage_parent(stack)
        kinetic_sasaki,family_lift,frame_data,b0,connection=geom
        p=zmod.CFG['parameters'];mx=p['m_x'];numh=CFG['finite_difference_eps']
        tags=sorted(traces)  # smoke tests three nodes of every authenticated case
        points=[];lifts=[];cases=[];sample_arrays={}
        sym_null,sym_rank=symplectic_vertical_nullity()
        if sym_null>1e-14 or sym_rank!=5:raise RuntimeError('SYMPLECTIC_VERTICAL_TEST_FAILED')
        for tag in tags:
            xi,z,C,g=traces[tag]
            xi=np.asarray(xi,float);z=np.asarray(z,float);g=np.asarray(g,float)
            if xi.shape!=(8961,) or z.shape!=(8961,11):raise RuntimeError('AUTHENTIC_TRACE_DIMENSION_MISMATCH')
            rule=tag.split('__')[1];k=float(zmod.CFG['kappa_rules'][rule])
            phase,omega,diagnostic=zmod.phase_and_source(tag,xi,z,g,torq)
            if diagnostic['max_source_10d_fit_error']>1e-6:raise RuntimeError('TRACE_PHASE_RECONSTRUCTION_BREACH')
            times=np.linspace(xi[0]+.25,xi[-1]-.25-.07,CFG['smoke_nodes'] if smoke else CFG['probe_nodes'])
            interpol=CubicSpline(xi,z,axis=0,extrapolate=False)
            case_p=[];case_l=[];Bstore=[];liftnames=['cartesian','generalized','sasaki','semispray','energy_shell','energy_shell_eta_0.5']
            for j,t in enumerate(times):
                zz=np.asarray(interpol(t)); ph=float(phase(t));rate=float(omega/expit(zz[8]))
                q,v,_,_=torq.embed(zz[None,:10],mx);q=q[0];v=v[0]
                dat=physical(q,v,ph,k,p)
                fxi=tsource.rhs_material_xi(zz,ph,omega,k,p,torq)
                a=tsource.physical_velocity_jacobian(zz,mx)@fxi/rate
                accerr=float(np.linalg.norm(dat['F']-a))
                if accerr>T['acceleration_reconstruction']:raise RuntimeError('PHYSICAL_FORCE_REPLAY_BREACH '+tag)
                if dat['dalembert_defect']>T['force_work']:raise RuntimeError('LAGRANGE_DALEMBERT_FORCE_BREACH')
                Fv=-dat['damp'];Fv_num=numerical_jac_v(q,v,ph,k,p,numh)
                derr=float(np.linalg.norm(Fv-Fv_num))
                if derr>T['velocity_jacobian']:raise RuntimeError('MODEL_VELOCITY_JACOBIAN_BREACH')
                curl_num=numerical_cross_curl(q,v,ph,k,p,numh)
                curl_err=abs(curl_num-dat['coupling_curl'])
                if curl_err>T['nonconservative_curl']:raise RuntimeError('COUPLING_FORCE_CURL_BREACH')
                J,D,E=frame_data(zz,mx,tsource)
                Lc=family_lift(zz,mx,tsource,0);Lg=family_lift(zz,mx,tsource,1)
                Ls,M,K,W=kinetic_sasaki(zz,mx,tsource)
                Lspray=semispray_lift(J,D,E,Fv)
                Gamma=connection(zz,fxi,omega,mx,tsource,v)
                Lenergy0=energy_shell_lift(J,D,E,dat['grad_q'],v)
                LenergyTilt=energy_shell_lift(J,D,E,dat['grad_q'],v,eta=.5,Gamma=Gamma)
                names_and_lifts=list(zip(liftnames,[Lc,Lg,Ls,Lspray,Lenergy0,LenergyTilt]))
                Bs=[]
                for name,L in names_and_lifts:
                    cJ=float(np.linalg.norm(J@L-np.eye(5)))
                    cE=float(np.linalg.norm(E@L))
                    if max(cJ,cE)>T['lift_constraint']:raise RuntimeError('LIFT_CONSTRAINT_BREACH_'+name)
                    velmatrix=D@L
                    B=b0(zz,omega,mx,tsource,L,v)
                    shell=float(np.linalg.norm(dat['grad_q']@J@L+v@D@L))
                    if name.startswith('energy_shell') and shell>T['energy_shell_constraint']:
                        raise RuntimeError('ENERGY_SHELL_CONSTRAINT_BREACH')
                    if name in ('cartesian','sasaki','semispray','energy_shell') and np.linalg.norm(B)>T['zero_lag_b0']:
                        raise RuntimeError('EXPECTED_ZERO_LAG_SPIN_BREACH_'+name)
                    Bs.append(B)
                    case_l.append(dict(case=tag,xi=float(t),lift=name,
                        b0_fro=float(np.linalg.norm(B)),velocity_change_fro=float(np.linalg.norm(velmatrix)),
                        lift_right_inverse_error=cJ,passive_phase_error=cE,
                        energy_shell_defect=shell,metric_cost=float(np.trace(L.T@M@L)),
                        min_singular_value=float(np.linalg.svd(L,compute_uv=False).min())))
                if not smoke:
                    idx=next((r for r in parent_rows if r['case']==tag and float(r['alpha'])==1.0),None)
                    if idx is None:raise RuntimeError('B_PARENT_MISSING_TAG')
                    if not np.isfinite(float(idx['mean_b0_fro'])):
                        raise RuntimeError('B_PARENT_NONFINITE')
                # Passive SO(5) frame transformation of all tensors (not a physical SO(5) symmetry).
                rng=np.random.default_rng(54+j%3)
                R0=rng.standard_normal((5,5));R0=0.13*(R0-R0.T)
                Q=expm(R0)
                e=v/np.linalg.norm(v);P=np.eye(5)-np.outer(e,e)
                Pq=np.eye(5)-np.outer(Q@e,Q@e)
                K0=D@Lg
                Bq=0.5*(Pq@(rate*Q@K0@Q.T)@Pq-Pq@(rate*Q@K0@Q.T).T@Pq)
                gaugeerr=float(np.linalg.norm(Bq-Q@Bs[1]@Q.T))
                if gaugeerr>T['gauge_covariance']:raise RuntimeError('PASSIVE_FRAME_COVARIANCE_BREACH')
                dphase_dt=float(phase.derivative()(t)*rate)
                lhs=float(v@dat['F']+dat['grad_q']@v+dat['dE_dphase']*dphase_dt)
                rhs=float(dat['work_no_phase']+dat['dE_dphase']*dphase_dt)
                workerr=abs(lhs-rhs)
                if workerr>T['force_work']:raise RuntimeError('LAGRANGE_DALEMBERT_ENERGY_BALANCE_BREACH')
                if np.linalg.norm(Bs[1]-b0(zz,omega,mx,tsource,Lg,v))>1e-12:raise RuntimeError('B0_MISMATCH')
                case_p.append(dict(case=tag,xi=float(t),phase=ph,kappa=k,
                    physical_speed=float(np.linalg.norm(v)),accel_replay_error=accerr,
                    velocity_derivative_error=derr,velocity_derivative_skew=float(np.linalg.norm(.5*(Fv-Fv.T))),
                    damping_min_eigen=float(np.linalg.eigvalsh(dat['damp']).min()),
                    force_curl_analytic=float(dat['coupling_curl']),force_curl_numeric=float(curl_num),
                    force_curl_error=curl_err,mechanical_energy=float(dat['energy']),
                    lagrange_dalembert_force_defect=dat['dalembert_defect'],
                    passive_frame_covariance_defect=gaugeerr,
                    active_force_fro=float(np.linalg.norm(dat['active'])),
                    work_balance_error=workerr,phase_dot=dphase_dt,
                    energy_rate=lhs,dissipative_plus_nonconservative_power=rhs,
                    symplectic_vertical_isotropy=sym_null,phase_space_sasaki_rank=int(np.linalg.matrix_rank(M)),
                    spray_cartesian_lift_distance=float(np.linalg.norm(Lspray-Lc)),
                    energy_shell_tilt_B0_fro=float(np.linalg.norm(Bs[-1]))))
                Bstore.append(Bs)
            if not smoke:
                expected_times=prev[tag+'__fixed_generalized_velocity__xi']
                if np.max(abs(expected_times-times))>1e-11:raise RuntimeError('PARENT_B_TIME_GRID_CHANGED')
                expected_B0=prev[tag+'__fixed_generalized_velocity__B0']
                delta=float(np.max(np.linalg.norm(np.asarray(Bstore)[:,1]-expected_B0,axis=(1,2))))
                if delta>T['parent_b0_tensor']:raise RuntimeError('PARENT_B_TENSOR_MISMATCH')
                expected_mean=next(float(r['mean_b0_fro']) for r in parent_rows if r['case']==tag and float(r['alpha'])==1.0)
                mean_gen=float(np.mean([r['b0_fro'] for r in case_l if r['lift']=='generalized']))
                if abs(expected_mean-mean_gen)>1e-9:raise RuntimeError('PARENT_B_SUMMARY_MISMATCH')
            else:delta=0.
            points.extend(case_p);lifts.extend(case_l)
            if not smoke:
                sample_arrays[tag+'__times']=times
                sample_arrays[tag+'__B0_lift']=np.asarray(Bstore)
                sample_arrays[tag+'__lifting_order']=np.array(liftnames)
            cases.append(dict(case=tag,n_nodes=len(times),mean_speed=float(np.mean([r['physical_speed'] for r in case_p])),
                max_accel_replay_error=max(r['accel_replay_error'] for r in case_p),
                max_velocity_jacobian_error=max(r['velocity_derivative_error'] for r in case_p),
                max_energy_balance_error=max(r['work_balance_error'] for r in case_p),
                mean_abs_nonpotential_curl=float(np.mean([abs(r['force_curl_analytic']) for r in case_p])),
                mean_generalized_B0=float(np.mean([r['b0_fro'] for r in case_l if r['lift']=='generalized'])),
                mean_semispray_B0=float(np.mean([r['b0_fro'] for r in case_l if r['lift']=='semispray'])),
                max_energy_shell_tilt_B0=max(r['energy_shell_tilt_B0_fro'] for r in case_p),
                min_sasaki_rank=min(r['phase_space_sasaki_rank'] for r in case_p),
                max_parent_generator_error=delta))
            print('V1854C_CASE',tag,'nodes',len(times),
                'mean_gen_B0',f'{cases[-1]["mean_generalized_B0"]:.8g}',
                'mean_spray_B0',f'{cases[-1]["mean_semispray_B0"]:.3g}',
                'nonpotential_curl',f'{cases[-1]["mean_abs_nonpotential_curl"]:.5g}',
                'max_shell_tilt_B0',f'{cases[-1]["max_energy_shell_tilt_B0"]:.5g}',flush=True)
        if smoke:
            print('AUTHENTIC_V1854C_SMOKE_PASS',len(points),'source nodes',len(lifts),'lift comparisons',flush=True)
            return
        if len(points)!=6*61 or len(lifts)!=6*61*6:raise RuntimeError('ROWS_INCOMPLETE')
        csvwrite('variational_force_balance.csv',points)
        csvwrite('variational_lift_comparison.csv',lifts)
        csvwrite('variational_case_summary.csv',cases)
        np.savez_compressed(OUT/'variational_lift_generators_5d.npz',**sample_arrays)
        report=dict(version='Q550-v18.54c',n_cases=len(cases),n_nodes=len(points),
          n_lift_rows=len(lifts),n_new_nonlinear_ivps=0,
          scientific_decision='AUTHENTIC_LAGRANGE_DALEMBERT_WORK_ACCOUNTED__SEMISPRAY_SYMMETRIC_DAMPING_ZERO_COMPLEMENT_SPIN__NO_UNIQUE_MATERIAL_LIFT',
          max_acceleration_replay_error=max(r['max_accel_replay_error'] for r in cases),
          max_velocity_derivative_error=max(r['max_velocity_jacobian_error'] for r in cases),
          max_force_energy_balance_error=max(r['max_energy_balance_error'] for r in cases),
          max_force_curl_derivative_error=max(r['force_curl_error'] for r in points),
          max_dalembert_force_defect=max(r['lagrange_dalembert_force_defect'] for r in points),
          max_passive_frame_covariance_error=max(r['passive_frame_covariance_defect'] for r in points),
          max_parent_54b_tensor_replay_error=max(r['max_parent_generator_error'] for r in cases),
          max_spray_spin=max(r['b0_fro'] for r in lifts if r['lift']=='semispray'),
          max_energy_shell_tilt_spin=max(r['b0_fro'] for r in lifts if r['lift']=='energy_shell_eta_0.5'),
          min_mean_noncurl=min(r['mean_abs_nonpotential_curl'] for r in cases),
          canonical_symplectic_vertical_isotropy=sym_null,canonical_symplectic_vertical_orthogonal_rank=sym_rank,
          ancestor=ancestry,
          limitations=[
            'The model contains dissipation, active x-force and external phase forcing; it is not a purely conservative Euler-Lagrange system.',
            'The Lagrange-dAlembert energy work identity is an exact accounting derived from the same source, not an independent empirical energy conservation law.',
            'The semispray connection is determined by the chosen flat mass-normalized physical coordinates, physical time, and frozen external phase convention; it is not proven a unique material connection.',
            'Canonical symplectic vertical orthogonality supplies no transverse horizontal selection; energy-shell tangency alone also leaves a vertical kernel.',
            'Nonzero complementary spin under an alternate energy-preserving lift demonstrates conditional nonuniqueness, not a new physical torque.',
            'The forcing phase is reconstructed from archived 10D source, not independently replayed; the trace extends formally beyond xi=25.6.',
            'No full 11D recurrence or material holonomy is claimed.'
          ])
        (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        text=('# Q550 v18.54c — Forced Variational Structure and Lift Selection\n\n'
            +'**'+report['scientific_decision']+'**\n\n'
            +f"Six authenticated trajectories; {len(points)} physical nodes; {len(lifts)} lift comparisons. Zero new physical IVPs.\n\n"
            +f"Max acceleration reconstruction error: {report['max_acceleration_replay_error']:.3e}. "
            +f"Max dF/dV discrepancy: {report['max_velocity_derivative_error']:.3e}. "
            +f"Max energy-work defect: {report['max_force_energy_balance_error']:.3e}.\n\n"
            +'The forced model admits a consistent Lagrange-dAlembert work account with nonpotential x-activity and damping. '
            +'The model-conditioned semispray connection gives zero complementary infinitesimal spin here because the physical velocity derivative is symmetric. '
            +'A different energy-shell-compatible lift can still have nonzero spin: neither the energy shell nor the velocity kinetic metric proves a unique material connection.\n')
        (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text(text,encoding='utf8')
        from plot_summary import plot
        plot(points,lifts,cases,OUT)
        print('V1854C',report['scientific_decision'],'POINTS',len(points),'LIFT_ROWS',len(lifts),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    if not(args.smoke or args.full):ap.error('choose --smoke or --full')
    run(smoke=args.smoke)
