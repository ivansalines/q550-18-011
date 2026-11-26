#!/usr/bin/env python3
"""Q550 v18.54b: physically grounded but nonunique 5D->11D lift selection.

Uses six authenticated 11D trajectories and phase source inherited from
v18.54a/v18.53z; no new nonlinear physical IVPs. Computes both algebraic
zero-lag generator family and a *finite-h frozen-Jacobian diagnostic*.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, io, json, sys, tempfile, zipfile
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from scipy.interpolate import CubicSpline
from lift_geometry import (kinetic_sasaki,family_lift,frame_data,metric_cost,b0,
    gauge_algebra_check, physical_kinematic_connection,connection_tilt_lift,skew)

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
OUT=ROOT/'results'
OUT.mkdir(parents=True,exist_ok=True)


def csvwrite(path,rows):
    if not rows:raise RuntimeError('NO_CSV_ROWS_'+str(path))
    cols=list(dict.fromkeys(k for r in rows for k in r.keys()))
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)

def parent_import(stack):
    """Authenticate and stage only the executable parts of a and its z parent."""
    p=ROOT/'inputs'/CFG['parent_a_filename']
    if not p.is_file():raise RuntimeError('PARENT_V1854A_MISSING')
    h=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
    if h!=CFG['parent_a_sha256']:raise RuntimeError('PARENT_V1854A_SHA256_MISMATCH')
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_v1854b_parent_a_')))
    with zipfile.ZipFile(p) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('PARENT_V1854A_ZIP_CRC_BREACH '+bad)
        roots={v.split('/')[0] for v in z.namelist() if '/' in v}
        if len(roots)!=1:raise RuntimeError('PARENT_V1854A_AMBIGUOUS_ROOT')
        root=next(iter(roots))+'/'
        counts={}
        for manifest in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            entries=json.loads(z.read(root+manifest))['files']
            for rel,digest in entries.items():
                with z.open(root+rel) as f:
                    hh=hashlib.sha256()
                    for data in iter(lambda:f.read(1024*1024),b''):hh.update(data)
                    if hh.hexdigest()!=digest:raise RuntimeError('PARENT_V1854A_MANIFEST_BREACH '+rel)
            counts[manifest]=len(entries)
        report=json.loads(z.read(root+'results/report.json'))
        if report.get('n_lift_cases')!=12 or report.get('n_horizon_rows')!=72:
            raise RuntimeError('PARENT_V1854A_INCOMPLETE')
        need=['inputs_config.json','scripts/run_audit.py','scripts/zero_lag_math.py',
              'scripts/verify_ancestry.py','inputs/v18_53z_authenticated_server_sendback.zip']
        for rel in need:
            path=temp/rel;path.parent.mkdir(parents=True,exist_ok=True)
            with z.open(root+rel) as i,path.open('wb') as o:
                import shutil;shutil.copyfileobj(i,o,1024*1024)
        mat=np.load(io.BytesIO(z.read(root+'results/zero_lag_and_finite_horizon_spin_matrices.npz')))
        mat_store={k:mat[k] for k in mat.files};mat.close()
    sys.path.insert(0,str(temp/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_v1854b_authenticated_a',temp/'scripts/run_audit.py')
    a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
    zmod=a.stage_z(stack)
    torq=zmod.pin_torque()
    tsource=__import__('tangent_source')
    _y,_x,_paths,traces,_yrows,ancestry=zmod.parent_import(stack,True)
    if len(traces)!=6:raise RuntimeError('NOT_SIX_HISTORICAL_Q550_TRACES')
    print('AUTHENTIC_PARENT_A_Z_Y_X_W_V_U_T_PASS',counts,flush=True)
    return zmod,torq,tsource,traces,mat_store,dict(parent_a=counts,**ancestry)


def finite_spin(zinterp,phase,omega,kappa,p,torq,tsource,t,h,alphas):
    """Freeze true historical 11D Jacobian at midpoint. Polar factor afterward."""
    z0=np.asarray(zinterp(t));z1=np.asarray(zinterp(t+h));zm=np.asarray(zinterp(t+h/2))
    A=tsource.jacobian_11d(zm,float(phase(t+h/2)),omega,kappa,p,torq)
    E=expm(h*A)
    J1=tsource.config_jacobian(z1,p['m_x'])
    vel=torq.embed(z0[None,:10],p['m_x'])[1][0]
    e=vel/np.linalg.norm(vel);P=np.eye(5)-np.outer(e,e)
    vals=[]
    for alpha in alphas:
        lift=family_lift(z0,p['m_x'],tsource,alpha)
        F=J1@E@lift
        U,s,Vh=np.linalg.svd(F);R=U@Vh
        if np.linalg.det(R)<=0 or s.min()<=1e-10:raise RuntimeError('FINITELAG_POLAR_NONPOSITIVE')
        Bh=skew(P@((R-R.T)/(2*h))@P)
        Banalytic=b0(z0,omega,p['m_x'],tsource,lift,vel)
        vals.append((float(alpha),Bh,Banalytic,float(s.max()/s.min())))
    return vals


def run(smoke=False):
    with ExitStack() as stack:
        zmod,torq,tsource,traces,prev,ancestry=parent_import(stack)
        mx=CFG['parameters']['m_x']
        tags=['original__shared'] if smoke else sorted(traces)
        alphas=CFG['alpha_values']
        probe_n=CFG['smoke_nodes'] if smoke else CFG['probe_nodes']
        point_rows=[];summary_rows=[];metric_rows=[];finite_rows=[];tilt_rows=[];gauge_rows=[];store={}
        for tag in tags:
            xi,z,C,g=traces[tag]
            xi=np.asarray(xi,float);z=np.asarray(z,float);g=np.asarray(g,float)
            if z.shape!=(8961,11) or len(xi)!=8961:raise RuntimeError('AUTHENTIC_TRACE_SHAPE_CHANGED')
            rule=tag.split('__')[1]
            phase,omega,diagnostic=zmod.phase_and_source(tag,xi,z,g,torq)
            if diagnostic['max_source_10d_fit_error']>CFG['max_source_reconstruction_error']:
                raise RuntimeError('SOURCE_PHASE_INVERSION_FAILED '+tag)
            grid=np.linspace(xi[0]+.25,xi[-1]-.25-CFG['horizons_xi'][0],probe_n)
            zinterp=CubicSpline(xi,z,axis=0,extrapolate=False)
            sampled=np.asarray(zinterp(grid))
            analytic=[]
            q_cost=[]
            tilted=[]
            near=[]
            for j,(tt,zz) in enumerate(zip(grid,sampled)):
                v=torq.embed(zz[None,:10],mx)[1][0]
                J,D,E=frame_data(zz,mx,tsource)
                Lc=tsource.tangent_lift(zz,mx,'fixed_cartesian_velocity')
                Lg=tsource.tangent_lift(zz,mx,'fixed_generalized_velocity')
                Lsel,M,ker,W=kinetic_sasaki(zz,mx,tsource)
                if np.linalg.norm(Lsel-Lc)>CFG['sasaki_lift_tolerance']:
                    raise RuntimeError('SASAKI_SELECTED_LIFT_DISAGREES_WITH_CARTESIAN')
                orth=float(np.linalg.norm(Lsel.T@M@ker))
                if orth>CFG['kinetic_orthogonality_tolerance']:
                    raise RuntimeError('KINETIC_ORTHOGONALITY_BREACH')
                min_eig=float(np.linalg.eigvalsh(M).min());cond=float(np.linalg.cond(M))
                if min_eig<=0:raise RuntimeError('NON_POSITIVE_AUGMENTED_STATE_METRIC')
                scale_selection_errors=[]
                for tau,mu in ((.5,.5),(.5,1.5),(1.,1.),(2.,.5),(2.,1.5)):
                    Lscaled,Mscaled,kscaled,_=kinetic_sasaki(zz,mx,tsource,tau,mu)
                    scale_selection_errors.append(float(np.linalg.norm(Lscaled-Lc)))
                    if np.linalg.eigvalsh(Mscaled).min()<=0:
                        raise RuntimeError('ALTERNATE_SASAKI_METRIC_NOT_POSITIVE')
                if max(scale_selection_errors)>CFG['sasaki_lift_tolerance']:
                    raise RuntimeError('SASAKI_SCALE_SELECTION_BREACH')
                Bgen=b0(zz,omega,mx,tsource,Lg,v)
                Bcart=b0(zz,omega,mx,tsource,Lc,v)
                analytic.append([b0(zz,omega,mx,tsource,family_lift(zz,mx,tsource,al),v) for al in alphas])
                if np.linalg.norm(Bcart)>CFG['cartesian_b0_tolerance']:
                    raise RuntimeError('NONZERO_CARTESIAN_B0')
                row=dict(case=tag,time=float(tt),kinetic_pullback_rank=int(np.linalg.matrix_rank(D)),
                         augmented_state_metric_min_eigen=min_eig,
                         augmented_state_metric_condition=cond,
                         sasaki_cartesian_lift_error=float(np.linalg.norm(Lsel-Lc)),
                         sasaki_scale_selection_max_error=max(scale_selection_errors),
                         kinetic_horizontal_orthogonality_error=orth,
                         sasaki_cost=metric_cost(Lsel,M),generalized_cost=metric_cost(Lg,M),
                         gen_vertical_velocity_defect=float(np.linalg.norm(D@Lg)),
                         rank_augmented_q_v_phase=int(np.linalg.matrix_rank(W)))
                metric_rows.append(row)
                for alpha,B in zip(alphas,analytic[-1]):
                    L=family_lift(zz,mx,tsource,alpha)
                    err=float(np.linalg.norm(B-alpha*Bgen))
                    if err>CFG['linear_alpha_identity_tolerance']:
                        raise RuntimeError('LINEAR_LIFT_ZERO_LAG_FAILURE')
                    point_rows.append(dict(case=tag,time=float(tt),alpha=float(alpha),
                        b0_fro=float(np.linalg.norm(B)),
                        b0_linearity_defect=err,energy_cost=metric_cost(L,M),
                        vertical_velocity_change=float(np.linalg.norm(D@L))))
                if j in (0,len(grid)//2,len(grid)-1):
                    gauge_rows.append(dict(case=tag,time=float(tt),**gauge_algebra_check(zz,mx,tsource,Lg,Bgen,seed=j+541)))
                # Alternative admissible state-metric connection: declared, noncanonical.
                fxi=tsource.rhs_material_xi(zz,float(phase(tt)),omega,
                         zmod.CFG['kappa_rules'][rule],zmod.CFG['parameters'],torq)
                Gamma=physical_kinematic_connection(zz,fxi,omega,mx,tsource,v)
                for eta in CFG['noncanonical_connection_eta']:
                    Le=connection_tilt_lift(zz,mx,tsource,Gamma,eta)
                    Be=b0(zz,omega,mx,tsource,Le,v)
                    dP=float(np.linalg.norm(D@Le+eta*Gamma))
                    if dP>CFG['kinetic_orthogonality_tolerance']:
                        raise RuntimeError('TILTED_CONNECTION_LIFT_BREACH')
                    tilt_rows.append(dict(case=tag,time=float(tt),eta=float(eta),
                      gamma_fro=float(np.linalg.norm(Gamma)),
                      gamma_complement_fro=float(np.linalg.norm(Be)),
                      constraint_defect=dP))
            analytic=np.asarray(analytic)
            store[tag+'__times']=grid
            store[tag+'__B0_alpha']=analytic
            if not smoke:
                # Identical 61 times as parent a: compare the analytic endpoints tensorially.
                expected_t=prev[tag+'__fixed_generalized_velocity__xi']
                if np.max(np.abs(grid-expected_t))>1e-12:
                    raise RuntimeError('PARENT_A_DIFFERENT_GRID')
                pgen=prev[tag+'__fixed_generalized_velocity__B0']
                pcar=prev[tag+'__fixed_cartesian_velocity__B0']
                generr=float(np.max(np.linalg.norm(analytic[:,-1]-pgen,axis=(1,2))))
                carerr=float(np.max(np.linalg.norm(analytic[:,0]-pcar,axis=(1,2))))
                if max(generr,carerr)>CFG['parent_tensor_match_tolerance']:
                    raise RuntimeError('PARENT_A_TENSOR_B0_DISAGREEMENT')
            else:generr=carerr=0.0
            # Finite lag: the map is linear in lift, but its polar part is not.
            choose=np.asarray(CFG['finite_alpha_values'],float)
            lagtimes=np.linspace(grid[0],grid[-1],CFG['finite_nodes_smoke'] if smoke else CFG['finite_nodes'])
            hs=CFG['horizons_xi'][:2] if smoke else CFG['horizons_xi']
            for h in hs:
                allerr={float(a):[] for a in choose};allcond=[]
                for t in lagtimes:
                    vals=finite_spin(zinterp,phase,omega,zmod.CFG['kappa_rules'][rule],
                                     zmod.CFG['parameters'],torq,tsource,float(t),float(h),choose)
                    for alpha,Bh,Bzero,condF in vals:
                        allerr[alpha].append(float(np.linalg.norm(Bh-Bzero)))
                        allcond.append(condF)
                for alpha,err in allerr.items():
                    finite_rows.append(dict(case=tag,h=float(h),alpha=alpha,
                         n_nodes=len(lagtimes),mean_error_to_B0=float(np.mean(err)),
                         max_error_to_B0=float(np.max(err)),max_finite_map_condition=float(max(allcond))))
            for alpha in alphas:
                subset=[r for r in point_rows if r['case']==tag and r['alpha']==alpha]
                summary_rows.append(dict(case=tag,alpha=float(alpha),
                   mean_b0_fro=float(np.mean([r['b0_fro'] for r in subset])),
                   max_b0_linearity_defect=max(r['b0_linearity_defect'] for r in subset),
                   mean_kinetic_cost=float(np.mean([r['energy_cost'] for r in subset])),
                   mean_vertical_velocity_defect=float(np.mean([r['vertical_velocity_change'] for r in subset])),
                   parent_cartesian_b0_max_err=carerr,parent_generalized_b0_max_err=generr))
            print('V1854B_CASE',tag,'nodes',len(grid),'mean_B0_gen',f'{summary_rows[-1]["mean_b0_fro"]:.9g}',
                  'max_sasaki_error',f'{max(r["sasaki_cartesian_lift_error"] for r in metric_rows if r["case"]==tag):.3g}',flush=True)
        if smoke:
            print('AUTHENTIC_V1854B_SMOKE_PASS',len(tags),'case',len(finite_rows),'finite comparisons',flush=True)
            return
        if (len(point_rows),len(summary_rows),len(finite_rows))!=(6*61*9,6*9,6*5*4):
            raise RuntimeError('AUDIT_COMPLETENESS_BREACH')
        for name,rows in [('horizontal_lift_family_points.csv',point_rows),
                          ('horizontal_lift_family_summary.csv',summary_rows),
                          ('kinetic_state_metric_selection.csv',metric_rows),
                          ('connection_extension_sensitivity.csv',tilt_rows),
                          ('finite_lag_alpha_scaling.csv',finite_rows),
                          ('gauge_pullback_checks.csv',gauge_rows)]:csvwrite(OUT/name,rows)
        np.savez_compressed(OUT/'analytic_lift_family_b0_matrices.npz',**store)
        maxsel=max(r['sasaki_cartesian_lift_error'] for r in metric_rows)
        maxlin=max(r['b0_linearity_defect'] for r in point_rows)
        maxparent=max(max(r['parent_generalized_b0_max_err'],r['parent_cartesian_b0_max_err']) for r in summary_rows)
        maxgauge=max(r['bivector_frame_return_error'] for r in gauge_rows)
        noncanon=max(r['gamma_complement_fro'] for r in tilt_rows)
        report=dict(version='Q550-v18.54b',
             scientific_decision='KINETIC_PULLBACK_DEGENERATE__CONDITIONAL_SASAKI_HORIZONTAL_SELECTION__ZERO_LAG_LIFT_FAMILY_ATTRIBUTED__NO_UNIQUE_MATERIAL_CONNECTION',
             n_authenticated_11d_traces=6,n_new_physical_ivps=0,
             n_analytic_lift_points=len(point_rows),n_finite_horizon_rows=len(finite_rows),
             n_kinetic_metric_points=len(metric_rows),n_connection_sensitivity_rows=len(tilt_rows),
             max_sasaki_cartesian_selection_error=maxsel,
             max_b0_linear_alpha_error=maxlin,max_parent_54a_b0_mismatch=maxparent,
             max_gauge_bivector_error=maxgauge,
             max_noncanonical_connection_b0_fro=noncanon,
             min_kinetic_pullback_rank=min(r['kinetic_pullback_rank'] for r in metric_rows),
             max_kinetic_pullback_rank=max(r['kinetic_pullback_rank'] for r in metric_rows),
             min_augmented_metric_eigen=min(r['augmented_state_metric_min_eigen'] for r in metric_rows),
             max_augmented_metric_cond=max(r['augmented_state_metric_condition'] for r in metric_rows),
             parent_ancestry=ancestry,
             limitations=[
                 'The physical kinetic energy defines a metric on configuration velocities; DV^T DV is only a degenerate 11D pullback.',
                 'A Sasaki-type product metric on (q,V,Theta) selects fixed Cartesian V for a horizontal lift; this is a declared phase-space extension, not a dynamical uniqueness theorem.',
                 'The passive Theta fiber requires an independent convention even though it does not enter the instantaneous complementary generator.',
                 'Alternative connection-tilted positive metrics select different lifts, so apparent uniqueness relies on additional connection assumptions.',
                 'Finite-horizon polarization uses the historical midpoint frozen-Jacobian approximation, not an exact variational flow.',
                 'The observed traces continue formally beyond xi=25.6; no 11D material closure or unique holonomy is proven.'
             ])
        (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('# Q550 v18.54b — Horizontal-Lift Family and Kinetic-Orthogonal Selection\n\n'
          + '**'+report['scientific_decision']+'**\n\n'
          + f"Authenticated traces: 6; analytic observations: {len(point_rows)}; finite horizon rows: {len(finite_rows)}; no new physical IVPs.\n\n"
          +f"Maximum Sasaki-vs-Cartesian lift discrepancy: {maxsel:.3e}. Maximum linear-alpha defect: {maxlin:.3e}.\n\n"
          +'The exact horizontal selection is conditional on the positive phase-space metric extension, not a unique material connection.\n',encoding='utf8')
        try:
            from plot_summary import plot
            plot(summary_rows,finite_rows,tilt_rows,OUT)
        except Exception as e:raise RuntimeError('PLOT_GENERATION_FAILURE '+repr(e))
        print('V1854B',report['scientific_decision'],'ANALYTIC_ROWS',len(point_rows),'FINITE_ROWS',len(finite_rows),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--full',action='store_true')
    a=p.parse_args()
    if not (a.smoke or a.full):p.error('choose --smoke or --full')
    run(smoke=a.smoke)
