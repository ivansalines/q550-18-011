#!/usr/bin/env python3
"""Recover completed Q550 v18.54c results after NumPy int64 JSON failure.

No nonlinear IVPs or rerun of the 2,196 lift comparisons. The parent
source manifest and authenticated archives are never modified.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, subprocess, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ORIGINAL='q550_lagrange_dalembert_variational_force_structure_semispray_horizontal_lift_energy_shell_nonuniqueness_v18_54c_bundle'
LABELS=['cartesian','generalized','sasaki','semispray','energy_shell','energy_shell_eta_0.5']
DECISION='AUTHENTIC_LAGRANGE_DALEMBERT_WORK_ACCOUNTED__SEMISPRAY_SYMMETRIC_DAMPING_ZERO_COMPLEMENT_SPIN__NO_UNIQUE_MATERIAL_LIFT'
LIMITATIONS=[
  'The model contains dissipation, active x-force and external phase forcing; it is not a purely conservative Euler-Lagrange system.',
  'The Lagrange-dAlembert energy work identity is an exact accounting derived from the same source, not an independent empirical energy conservation law.',
  'The semispray connection is determined by the chosen flat mass-normalized physical coordinates, physical time, and frozen external phase convention; it is not proven a unique material connection.',
  'Canonical symplectic vertical orthogonality supplies no transverse horizontal selection; energy-shell tangency alone also leaves a vertical kernel.',
  'Nonzero complementary spin under an alternate energy-preserving lift demonstrates conditional nonuniqueness, not a new physical torque.',
  'The forcing phase is reconstructed from archived 10D source, not independently replayed; the trace extends formally beyond xi=25.6.',
  'No full 11D recurrence or material holonomy is claimed.'
]

def load_csv(p):
    if not p.is_file():raise RuntimeError('MISSING_RECORDED_RESULT '+str(p))
    with p.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))

def as_float(x):
    y=float(x)
    if not np.isfinite(y):raise RuntimeError('NONFINITE_RESULT '+str(x))
    return y

def finite_max(rows,key):return max(as_float(x[key]) for x in rows)
def finite_min(rows,key):return min(as_float(x[key]) for x in rows)

def check_saved_data(out):
    pts=load_csv(out/'variational_force_balance.csv')
    lft=load_csv(out/'variational_lift_comparison.csv')
    cases=load_csv(out/'variational_case_summary.csv')
    if (len(pts),len(lft),len(cases))!=(366,2196,6):
        raise RuntimeError(f'INCOMPLETE_SAVED_ROWS {(len(pts),len(lft),len(cases))} expected (366,2196,6)')
    tags=[x['case'] for x in cases]
    if len(set(tags))!=6 or set(tags)!=set(x['case'] for x in pts) or set(tags)!=set(x['case'] for x in lft):
        raise RuntimeError('CASE_LABEL_INCONSISTENCY')
    pcount=Counter(r['case'] for r in pts)
    lcount=Counter((r['case'],r['lift']) for r in lft)
    if any(pcount[t]!=61 for t in tags) or any(lcount[t,l]!=61 for t in tags for l in LABELS):
        raise RuntimeError('MISSING_PHYSICAL_NODES_OR_LIFTS')
    if {r['lift'] for r in lft}!=set(LABELS):raise RuntimeError('UNEXPECTED_LIFT')
    npz=out/'variational_lift_generators_5d.npz'
    if not npz.exists():raise RuntimeError('MISSING_GENERATOR_NPZ')
    max_norm_diff=0.0;max_skew=0.0;max_time_diff=0.0
    with np.load(npz,allow_pickle=False) as z:
        for tag in tags:
            pre=tag+'__'
            ts=np.asarray(z[pre+'times'],float)
            B=np.asarray(z[pre+'B0_lift'],float)
            order=[str(a) for a in z[pre+'lifting_order']]
            if order!=LABELS or ts.shape!=(61,) or B.shape!=(61,6,5,5):
                raise RuntimeError('GENERATOR_SHAPE_OR_ORDER_MISMATCH '+tag)
            if not np.all(np.isfinite(B)) or not np.all(np.diff(ts)>0):
                raise RuntimeError('NONFINITE_OR_NONMONOTONE_GENERATORS '+tag)
            pt=sorted((x for x in pts if x['case']==tag),key=lambda x:float(x['xi']))
            max_time_diff=max(max_time_diff,float(np.max(np.abs(ts-np.array([as_float(x['xi']) for x in pt])))))
            max_skew=max(max_skew,float(np.max(np.abs(B+np.swapaxes(B,-1,-2)))))
            for i,l in enumerate(order):
                ls=sorted((x for x in lft if x['case']==tag and x['lift']==l),key=lambda x:float(x['xi']))
                archived=np.array([as_float(x['b0_fro']) for x in ls])
                calc=np.linalg.norm(B[:,i],axis=(1,2))
                max_norm_diff=max(max_norm_diff,float(np.max(np.abs(archived-calc))))
    if max_norm_diff>2e-10 or max_time_diff>1e-10 or max_skew>1e-9:
        raise RuntimeError(f'SAVED_GENERATOR_INCONSISTENCY norm={max_norm_diff} time={max_time_diff} skew={max_skew}')
    return pts,lft,cases,{'matrix_norm_error':max_norm_diff,'time_error':max_time_diff,'skew_error':max_skew}

def load_ancestry(root):
    cfg=json.loads((root/'inputs_config.json').read_text(encoding='utf-8'))
    parent=root/'inputs'/cfg['parent_b_filename']
    with parent.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    if sha!=cfg['parent_b_sha256']:raise RuntimeError('PARENT_B_DIGEST_MISMATCH')
    with zipfile.ZipFile(parent) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('PARENT_B_BAD_CRC '+bad)
        prefix=next(x[:x.index('/')+1] for x in z.namelist() if '/' in x)
        counts={}
        for m in ['SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json']:
            content=json.loads(z.read(prefix+m))['files'];counts[m]=len(content)
            for rel,want in content.items():
                with z.open(prefix+rel) as f:
                    h=hashlib.sha256()
                    for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
                if h.hexdigest()!=want:raise RuntimeError('PARENT_B_MANIFEST_MISMATCH '+rel)
        parent_report=json.loads(z.read(prefix+'results/report.json'))
        if parent_report.get('n_analytic_lift_points')!=3294 or parent_report.get('n_finite_horizon_rows')!=120:
            raise RuntimeError('PARENT_B_SCIENTIFIC_COMPLETENESS_BREACH')
        anc=parent_report['parent_ancestry']
        return {'parent_b':counts,**anc}

def report_from_csv(points,lifts,cases,ancestry):
    # These two ranks live on different spaces and must NEVER be conflated.
    # The rank archived per node is rank(M), where M is the positive-definite
    # 11x11 Sasaki-type state metric from kinetic_sasaki(). Hence rank(M)=11.
    sasaki_ranks={int(as_float(x['phase_space_sasaki_rank'])) for x in points}
    if sasaki_ranks!={11}:
        raise RuntimeError('PHASE_SPACE_SASAKI_RANK_MISMATCH '+str(sasaki_ranks)+' expected {11}')
    case_ranks={int(as_float(x['min_sasaki_rank'])) for x in cases}
    if case_ranks!={11}:
        raise RuntimeError('CASE_SASAKI_RANK_MISMATCH '+str(case_ranks)+' expected {11}')
    # On the canonical 10D (q,p) symplectic phase space, the vertical fiber
    # is 5-dimensional Lagrangian; rank(V^T Omega)=5 and V^T Omega V=0.
    # Reevaluate the exact original helper independently of the Sasaki CSV.
    original_src=Path(__file__).resolve().parents[2]/ORIGINAL/'scripts'/'variational_geometry.py'
    if not original_src.is_file():
        raise RuntimeError('ORIGINAL_SYMPLECTIC_HELPER_MISSING')
    import importlib.util
    spec=importlib.util.spec_from_file_location('v1854c_original_variational_geometry',original_src)
    original=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    computed_null,vertical_rank=original.symplectic_vertical_nullity()
    if vertical_rank!=5 or computed_null>1e-14:
        raise RuntimeError(f'ORIGINAL_VERTICAL_SYMPLECTIC_GEOMETRY_MISMATCH rank={vertical_rank} isotropy={computed_null}')
    symnull=max(abs(as_float(x['symplectic_vertical_isotropy'])) for x in points)
    if symnull>1e-14 or abs(symnull-computed_null)>1e-14:
        raise RuntimeError('VERTICAL_ISOTROPY_MISMATCH')
    return dict(version='Q550-v18.54c', n_cases=len(cases),n_nodes=len(points),n_lift_rows=len(lifts),
        n_new_nonlinear_ivps=0,scientific_decision=DECISION,
        max_acceleration_replay_error=finite_max(cases,'max_accel_replay_error'),
        max_velocity_derivative_error=finite_max(cases,'max_velocity_jacobian_error'),
        max_force_energy_balance_error=finite_max(cases,'max_energy_balance_error'),
        max_force_curl_derivative_error=finite_max(points,'force_curl_error'),
        max_dalembert_force_defect=finite_max(points,'lagrange_dalembert_force_defect'),
        max_passive_frame_covariance_error=finite_max(points,'passive_frame_covariance_defect'),
        max_parent_54b_tensor_replay_error=finite_max(cases,'max_parent_generator_error'),
        max_spray_spin=max(as_float(r['b0_fro']) for r in lifts if r['lift']=='semispray'),
        max_energy_shell_tilt_spin=max(as_float(r['b0_fro']) for r in lifts if r['lift']=='energy_shell_eta_0.5'),
        min_mean_noncurl=finite_min(cases,'mean_abs_nonpotential_curl'),
        canonical_symplectic_vertical_isotropy=symnull,
        canonical_symplectic_vertical_orthogonal_rank=int(vertical_rank),
        phase_space_sasaki_metric_rank=11,
        ancestor=ancestry,limitations=LIMITATIONS)

def report_md(r):
    return ('# Q550 v18.54c — Forced Variational Structure and Lift Selection\n\n'
        +'**'+r['scientific_decision']+'**\n\n'
        +f"Six authenticated trajectories; {r['n_nodes']} physical nodes; {r['n_lift_rows']} lift comparisons. Zero new physical IVPs.\n\n"
        +f"Max acceleration reconstruction error: {r['max_acceleration_replay_error']:.3e}. "
        +f"Max dF/dV discrepancy: {r['max_velocity_derivative_error']:.3e}. "
        +f"Max energy-work defect: {r['max_force_energy_balance_error']:.3e}.\n\n"
        +f"Rank audit: 11D Sasaki metric rank {r['phase_space_sasaki_metric_rank']}; canonical symplectic vertical map rank {r['canonical_symplectic_vertical_orthogonal_rank']} (distinct spaces).\n\n"
        +'The forced model admits a consistent Lagrange-dAlembert work account with nonpotential x-activity and damping. '
        +'The model-conditioned semispray connection gives zero complementary infinitesimal spin here because the physical velocity derivative is symmetric. '
        +'A different energy-shell-compatible lift can still have nonzero spin: neither the energy shell nor the velocity kinetic metric proves a unique material connection.\n')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original-root',type=Path,default=Path(__file__).resolve().parents[2]/ORIGINAL)
    args=parser.parse_args();root=args.original_root.resolve()
    if root.name!=ORIGINAL:raise RuntimeError('UNEXPECTED_ORIGINAL_ROOT '+str(root))
    if not (root/'scripts/run_audit.py').exists():raise RuntimeError('ORIGINAL_SCRIPT_MISSING')
    print('RECOVERY_MODE_EXISTING_OUTPUTS_ONLY',flush=True)
    # Preserve the original source manifest and parent; no patching of run_audit.py.
    for script in ('verify_manifest.py','verify_ancestry.py'):
        subprocess.run([sys.executable,str(root/'scripts'/script)],check=True,cwd=root)
    out=root/'results'
    points,lifts,cases,checks=check_saved_data(out)
    anc=load_ancestry(root)
    report=report_from_csv(points,lifts,cases,anc)
    print('TWO_RANKS_VERIFIED Sasaki11D',report['phase_space_sasaki_metric_rank'],
        'symplectic_vertical',report['canonical_symplectic_vertical_orthogonal_rank'],flush=True)
    # JSON quantities are native int/float, not NumPy scalar types.
    report_json=json.dumps(report,indent=2,allow_nan=False)+'\n'
    print('RECOVERY_ROWS_PASS',len(points),len(lifts),len(cases),'NPZ',checks,flush=True)
    # Keep the original 366/2196-row numerical CSV and NPZ files byte-for-byte untouched.
    # The original report writing failed; regenerate only report, figures, and sendback.
    (out/'report.json').write_text(report_json,encoding='utf-8')
    (out/'SCIENTIFIC_REPORT_SERVER.md').write_text(report_md(report),encoding='utf-8')
    sys.path.insert(0,str(root/'scripts'))
    from plot_summary import plot
    def convert(rows):
        return [{k:(v if k in ('case','lift') else as_float(v)) for k,v in row.items()} for row in rows]
    plot(convert(points),convert(lifts),convert(cases),out)
    subprocess.run([sys.executable,str(root/'scripts/package_sendback.py')],check=True,cwd=root)
    target=root.parent/(root.name+'_server_sendback.zip')
    with zipfile.ZipFile(target) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('RECOVERED_ZIP_CRC_BAD '+bad)
        prefix=root.name+'/'
        manifest=json.loads(z.read(prefix+'OUTPUT_MANIFEST.json'))['files']
        if len(manifest)!=8:raise RuntimeError('OUTPUT_MANIFEST_COUNT '+str(len(manifest)))
        for rel,want in manifest.items():
            h=hashlib.sha256(z.read(prefix+rel)).hexdigest()
            if h!=want:raise RuntimeError('RECOVERED_OUTPUT_HASH_MISMATCH '+rel)
    print('V1854C_RECOVERY_COMPLETE_AUTHENTIC',target.name,'OUTPUT_FILES',len(manifest),flush=True)

if __name__=='__main__':main()
