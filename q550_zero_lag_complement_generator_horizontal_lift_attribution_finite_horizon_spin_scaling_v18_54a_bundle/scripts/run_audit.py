#!/usr/bin/env python3
"""Q550 v18.54a: horizontal-lift zero-lag generator vs finite-horizon spin.

No nonlinear 11D IVPs. The historical v18.53z phase is source-conditioned.
The finite-h approximation is the same frozen-midpoint tangent prescription
as parent z, now sampled on a dyadic sequence and compared with analytic B0.
"""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,importlib,json,sys,tempfile,zipfile
from pathlib import Path
from contextlib import ExitStack
import numpy as np
from zero_lag_math import analytic_generator,directional_jacobian_consistency,rotation_pullback_check
from verify_ancestry import check as check_parent
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text());OUT=ROOT/'results'

def csvwrite(path,rows):
    if not rows:raise RuntimeError('NO_ROWS_FOR_'+path.name)
    cols=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def stage_z(stack):
    p=ROOT/'inputs'/CFG['parent_z_filename']
    root=check_parent()['root']
    stage=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='Q550_v1854a_z_')))
    need=['inputs_config.json',
          'reference/torque_math_v18_53f_authenticated.py',
          'scripts/run_audit.py','scripts/tangent_source.py',
          'scripts/connection_math.py','scripts/complement_frame.py',
          'inputs/v18_53y_authenticated_server_sendback.zip']
    with zipfile.ZipFile(p) as src:
        for rel in need:
            out=stage/rel;out.parent.mkdir(parents=True,exist_ok=True)
            with src.open(root+rel) as f, out.open('wb') as g:
                import shutil;shutil.copyfileobj(f,g,1024*1024)
    sys.path.insert(0,str(stage/'scripts'))
    spec=importlib.util.spec_from_file_location('q550_v1854a_authenticated_z',stage/'scripts/run_audit.py')
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    return module

def run(smoke=False):
    OUT.mkdir(exist_ok=True)
    with ExitStack() as stack:
        parent=stage_z(stack)
        torque=parent.pin_torque()
        tsource=importlib.import_module("tangent_source")
        _y,_x,_paths,traces,_yrows,ancestry=parent.parent_import(stack,True)
        if len(traces)!=6:raise RuntimeError('NOT_SIX_AUTHENTIC_11D_CASES')
        tags=['original__shared'] if smoke else sorted(traces)
        src_rows=[];lag_rows=[];limit_rows=[];point_rows=[];gauge_rows=[];mat_store={}
        hlist=np.array(CFG['horizons_xi'],float)
        if smoke:hlist=hlist[:3]
        for tag in tags:
            xi,z,C,g=traces[tag]
            xi=np.asarray(xi,float);z=np.asarray(z,float);g=np.asarray(g,float)
            if z.shape!=(8961,11) or len(xi)!=8961:raise RuntimeError('UNEXPECTED_AUTHENTIC_TRACE_SHAPE')
            rule=tag.split('__')[1];kap=parent.CFG['kappa_rules'][rule]
            phase,omega,diag=parent.phase_and_source(tag,xi,z,g,torque)
            src_rows.append(dict(case=tag,omega=omega,**diag))
            if diag['max_source_10d_fit_error']>CFG['phase_source_max_error']:
                raise RuntimeError('AUTHENTIC_PHASE_SOURCE_BREACH '+tag)
            # Avoid trace endpoints so cubic spline and finite horizon have full support.
            times=np.linspace(xi[0]+.25,xi[-1]-.25-CFG['horizons_xi'][0],
                              CFG['probe_nodes_smoke'] if smoke else CFG['probe_nodes'])
            from scipy.interpolate import CubicSpline
            zinterp=CubicSpline(xi,z,axis=0,extrapolate=False)
            zpoints=zinterp(times)
            for mode in ('fixed_cartesian_velocity','fixed_generalized_velocity'):
                direct=[];dvelocity=[];dclock=[];dspeed=[]
                for zk in zpoints:
                    B,checks,_=analytic_generator(zk,omega,CFG['parameters'],torque,tsource,mode)
                    direct.append(B);dvelocity.append(checks['zero_lift_velocity_defect'])
                    dclock.append(checks['clock_projected_defect']);dspeed.append(checks['speed'])
                B0=np.asarray(direct)
                if mode=='fixed_cartesian_velocity' and np.max(np.linalg.norm(B0,axis=(1,2)))>CFG['cartesian_zero_tolerance']:
                    raise RuntimeError('CARTESIAN_ZERO_LAG_IDENTITY_BREACH')
                if min(dspeed)<CFG['speed_floor']:raise RuntimeError('KINETIC_SPEED_TOO_SMALL')
                finite=[]
                for h in hlist:
                    bh,cond=parent.finite_lag_spin(xi,z,phase,omega,kap,CFG['parameters'],torque,
                                                   times,float(h),mode)
                    finite.append(bh)
                    delta=bh-B0
                    row=dict(case=tag,mode=mode,h=float(h),nodes=len(times),
                       analytic_b0_mean_fro=float(np.mean(np.linalg.norm(B0,axis=(1,2)))),
                       analytic_b0_max_fro=float(np.max(np.linalg.norm(B0,axis=(1,2)))),
                       finite_bh_mean_fro=float(np.mean(np.linalg.norm(bh,axis=(1,2)))),
                       finite_bh_max_fro=float(np.max(np.linalg.norm(bh,axis=(1,2)))),
                       difference_to_b0_mean_fro=float(np.mean(np.linalg.norm(delta,axis=(1,2)))),
                       difference_to_b0_max_fro=float(np.max(np.linalg.norm(delta,axis=(1,2)))),
                       difference_per_h_mean_fro=float(np.mean(np.linalg.norm(delta,axis=(1,2)))/h),
                       **cond)
                    lag_rows.append(row)
                    for ti,t in enumerate(times):
                        point_rows.append(dict(case=tag,mode=mode,time=float(t),h=float(h),
                           b0_fro=float(np.linalg.norm(B0[ti])),bh_fro=float(np.linalg.norm(bh[ti])),
                           delta_fro=float(np.linalg.norm(delta[ti])),delta_per_h_fro=float(np.linalg.norm(delta[ti])/h)))
                    print('HORIZON',tag,mode,'h',f'{h:.8g}','mean_B',f'{row["finite_bh_mean_fro"]:.8g}',
                          'mean_B_minus_B0',f'{row["difference_to_b0_mean_fro"]:.8g}',flush=True)
                finite=np.asarray(finite)
                # Unconstrained quadratic extrapolation of matrix entries at each node.
                small=min(4,len(hlist))
                design=np.stack([np.ones(small),hlist[-small:],hlist[-small:]**2],axis=1)
                solved=np.linalg.lstsq(design,finite[-small:].reshape(small,-1),rcond=None)[0]
                extrap=solved[0].reshape(B0.shape)
                b1=solved[1].reshape(B0.shape)
                defect=np.linalg.norm(extrap-B0,axis=(1,2))
                mean_fro=[float(np.mean(np.linalg.norm(b,axis=(1,2)))) for b in finite]
                corr=[float(np.mean(np.linalg.norm(b-B0,axis=(1,2)))) for b in finite]
                ratios=[corr[i]/max(corr[i+1],1e-15) for i in range(len(hlist)-1)]
                lim=dict(case=tag,mode=mode,analytic_b0_mean_fro=float(np.mean(np.linalg.norm(B0,axis=(1,2)))),
                    analytic_b0_max_fro=float(np.max(np.linalg.norm(B0,axis=(1,2)))),
                    fitted_b0_mean_fro=float(np.mean(np.linalg.norm(extrap,axis=(1,2)))),
                    fitted_b0_analytic_mean_error=float(np.mean(defect)),
                    fitted_b0_analytic_max_error=float(np.max(defect)),
                    smallest_h=float(hlist[-1]),largest_h=float(hlist[0]),
                    smallest_h_delta_mean_fro=float(corr[-1]),
                    smallest_h_delta_per_h_mean_fro=float(corr[-1]/hlist[-1]),
                    last_pair_linear_ratio=float(ratios[-1]),
                    predicted_first_order_b1_mean_fro=float(np.mean(np.linalg.norm(b1,axis=(1,2)))),
                    max_fixed_velocity_lift_defect=float(max(dvelocity)),
                    max_clock_projected_defect=float(max(dclock)),
                    min_speed=float(min(dspeed)))
                limit_rows.append(lim)
                print('ZERO_LAG_LIFT',tag,mode,'B0_mean',f'{lim["analytic_b0_mean_fro"]:.9g}', 'fit_B0_error',f'{lim["fitted_b0_analytic_max_error"]:.4g}', 'last_ratio',f'{lim["last_pair_linear_ratio"]:.6g}',flush=True)
                # At a sparse set of real nodes, test B0 against Dq(z)' + J A tangent expansion.
                ids=np.linspace(0,len(times)-1,5 if smoke else 11,dtype=int)
                jacerror=[]
                for ti in ids:
                    ze=zpoints[ti];t=float(times[ti]);check=directional_jacobian_consistency(
                        ze,float(phase(t)),omega,kap,CFG['parameters'],torque,tsource)
                    jacerror.append(check[mode])
                gauge=rotation_gauge(B0,finite[-1],times,tag,mode)
                gauge_rows.append(dict(case=tag,mode=mode,analytic_variational_identity_max_rel=float(max(jacerror)),**gauge))
                mat_store[tag+'__'+mode+'__xi']=times
                mat_store[tag+'__'+mode+'__B0']=B0
                mat_store[tag+'__'+mode+'__B_h']=finite
                mat_store[tag+'__'+mode+'__B_fit0']=extrap
            print('CASE_COMPLETE',tag,flush=True)
        if smoke:
            print('AUTHENTIC_SMOKE_PASS',len(limit_rows),'lift cases', 'MAX_VARIATIONAL_ERROR', max(r['analytic_variational_identity_max_rel'] for r in gauge_rows),flush=True)
            return
        if len(limit_rows)!=12 or len(lag_rows)!=72:raise RuntimeError('EXPECTED_12_LIFTS_72_HORIZONS')
        if max(r['analytic_variational_identity_max_rel'] for r in gauge_rows)>CFG['variational_identity_tolerance']:
            raise RuntimeError('ANALYTIC_VARIATIONAL_IDENTITY_UNSTABLE')
        csvwrite(OUT/'zero_lag_lift_limit_summary.csv',limit_rows)
        csvwrite(OUT/'finite_horizon_spin_scaling.csv',lag_rows)
        csvwrite(OUT/'pointwise_horizon_scaling.csv',point_rows)
        csvwrite(OUT/'authentic_phase_source_checks.csv',src_rows)
        csvwrite(OUT/'analytic_generator_covariance.csv',gauge_rows)
        np.savez_compressed(OUT/'zero_lag_and_finite_horizon_spin_matrices.npz',**mat_store)
        mean_ratio_cart=[r['last_pair_linear_ratio'] for r in limit_rows if r['mode']=='fixed_cartesian_velocity']
        fit_floor=max(r['fitted_b0_analytic_max_error'] for r in limit_rows)
        ratios=[r['last_pair_linear_ratio'] for r in limit_rows]
        converged=(fit_floor<CFG['fit_intercept_tolerance_abs'] and
                  all(CFG['last_ratio_min'] <= t <= CFG['last_ratio_max'] for t in ratios))
        decision=('ANALYTIC_CARTESIAN_ZERO_LAG_AND_FINITE_HORIZON_SCALING_SUPPORTED__LIFT_DEPENDENT_GENERATOR__NO_MATERIAL_HOLONOMY'
                  if converged else 'ANALYTIC_ZERO_LAG_IDENTITIES__FINITE_HORIZON_EXTRAPOLATION_UNRESOLVED__NO_MATERIAL_HOLONOMY')
        report=dict(version='Q550-v18.54a',scientific_decision=decision,
          finite_horizon_convergence_gate_pass=bool(converged),
          n_authentic_11d_traces=6,n_new_nonlinear_ivps=0,n_lift_cases=12,
          n_horizon_rows=len(lag_rows),n_sampled_matrix_nodes=len(point_rows),
          horizons=hlist.tolist(),
          max_cartesian_analytic_b0_fro=max(r['analytic_b0_max_fro'] for r in limit_rows if r['mode']=='fixed_cartesian_velocity'),
          generalized_analytic_b0_mean_fro=[r['analytic_b0_mean_fro'] for r in limit_rows if r['mode']=='fixed_generalized_velocity'],
          last_cartesian_dyadic_ratios=mean_ratio_cart,
          max_fitted_intercept_discrepancy=max(r['fitted_b0_analytic_max_error'] for r in limit_rows),
          max_variational_identity_error=max(r['analytic_variational_identity_max_rel'] for r in gauge_rows),
          max_gauge_pullback_error=max(r['max_gauge_pullback_error'] for r in gauge_rows),
          ancestor_manifest_counts=ancestry,
          limitations=[
            'A fixed Cartesian velocity lift forces the analytic projected zero-lag generator to zero by construction; this is not an independently observed material cancellation.',
            'A fixed generalized velocity lift has a different infinitesimal generator; the choice of 5D-to-11D horizontal lift is not unique.',
            'Finite-horizon fields use the authenticated midpoint frozen-Jacobian tangent approximation and interpolated trajectory, not an exact continuous-time variational propagator.',
            'The external phase is reconstructed from the same authenticated 10D source used in v18.53z.',
            'The SO(5) gauge test certifies algebraic covariance, not unique physical holonomy.',
            'The formal continuation after xi=25.6 remains a limitation; no 11D material recurrence is established.'
          ])
        (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text(
          '# Q550 v18.54a — Zero-Lag Complement Generator & Finite-Horizon Spin\n\n'
          +report['scientific_decision']+'\n\n'
          +f"Historical 11D traces: 6. Lift cases: 12. Horizon comparisons: {len(lag_rows)}. "
          +f"New nonlinear IVPs: 0.\n\n"
          +f"Max analytic Cartesian B0 Frobenius: {report['max_cartesian_analytic_b0_fro']:.6g}. "
          +f"Max unconstrained fit-to-analytic intercept error: {report['max_fitted_intercept_discrepancy']:.6g}.\n\n"
          +"A finite-h complementary rotation is not necessarily a nonzero infinitesimal material spin.\n")
        try:
            from plot_scaling import plot
            plot(lag_rows,limit_rows,OUT)
        except Exception as e:raise RuntimeError('FIGURE_GENERATION_FAILURE '+repr(e))
        print('V1854A',report['scientific_decision'],'CASES',len(limit_rows),'HORIZON_ROWS',len(lag_rows),flush=True)

def rotation_gauge(B0,Bh,ts,tag,mode):
    # Q is a fixed, deterministic SO(5) gauge; homogenous B and induced 10D transformation.
    import hashlib
    from scipy.linalg import expm
    seed=int(hashlib.sha256((tag+'--'+mode).encode()).hexdigest()[:8],16)
    rng=np.random.default_rng(seed)
    X=rng.standard_normal((5,5));Q=expm(.29*(X-X.T))
    back=0.;anti=0.
    for a,b in zip(B0,Bh):
        for m in (a,b):
            v=Q@m@Q.T
            back=max(back,float(np.linalg.norm(Q.T@v@Q-m)))
            anti=max(anti,float(np.linalg.norm(v+v.T)))
    return dict(max_gauge_pullback_error=back,max_gauge_skew_defect=anti)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--full',action='store_true')
    a=p.parse_args()
    if not (a.smoke or a.full):p.error('select --smoke or --full')
    run(smoke=a.smoke)
