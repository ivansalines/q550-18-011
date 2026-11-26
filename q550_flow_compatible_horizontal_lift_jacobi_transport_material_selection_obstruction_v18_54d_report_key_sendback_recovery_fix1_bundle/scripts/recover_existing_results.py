#!/usr/bin/env python3
"""Q550 v18.54d post-crash recovery from authenticated, already computed outputs.

No Jacobi IVP and no nonlinear Q550 integration occurs in this file.
It never changes the six original numeric CSV/NPZ products or source scripts.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, sys
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
import numpy as np

TAGS=tuple(a+'__'+b for a in ('autonomous','original') for b in ('autonomous','original','shared'))
LIFTS=('cartesian','generalized','sasaki','semispray','energy_shell','energy_shell_eta_0.5')
NUMERIC=(
 'flow_local_horizontal_defects.csv',
 'flow_finite_horizon_jacobi_defects.csv',
 'flow_case_lift_summary.csv',
 'flow_model_trace_consistency.csv',
 'flow_passive_covariance.csv',
 'flow_horizontal_matrices_11d.npz',
)
COUNTS={
 'flow_local_horizontal_defects.csv':2196,
 'flow_finite_horizon_jacobi_defects.csv':1872,
 'flow_case_lift_summary.csv':36,
 'flow_model_trace_consistency.csv':366,
 'flow_passive_covariance.csv':48,
}
REQUIRED={
 'flow_local_horizontal_defects.csv':('case','xi','lift','C_model_fro','C_model_trace_difference','C_phase_obstruction','trace_model_dynamics_residual'),
 'flow_finite_horizon_jacobi_defects.csv':('case','xi','h','lift','jacobi_vertical_normalized','flow_induced_phase_constraint_defect','projected_q_condition'),
 'flow_case_lift_summary.csv':('case','lift','mean_C_model','max_q_condition'),
 'flow_model_trace_consistency.csv':('case','xi','trace_model_tangent_residual','trace_model_tangent_residual_relative'),
 'flow_passive_covariance.csv':('case','xi','h','covariance_defect'),
}

def sha256(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read_checked_csv(path,n):
    with path.open(newline='',encoding='utf8') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames is None:raise RuntimeError('MISSING_CSV_HEADER '+path.name)
        fields=set(reader.fieldnames)
        for col in REQUIRED[path.name]:
            if col not in fields:raise RuntimeError('MISSING_COLUMN '+path.name+' '+col)
        rows=list(reader)
    if len(rows)!=n:raise RuntimeError(f'ROW_COUNT_BREACH {path.name} {len(rows)} != {n}')
    for row in rows:
        if row.get('case') not in TAGS:raise RuntimeError('UNKNOWN_Q550_CASE '+str(row.get('case')))
        if 'lift' in row and row['lift'] not in LIFTS:raise RuntimeError('UNKNOWN_LIFT '+str(row['lift']))
        for col,val in row.items():
            if col in ('case','lift'):continue
            try:
                q=float(val)
            except (ValueError,TypeError):raise RuntimeError('INVALID_NUMERIC '+path.name+' '+col)
            if not np.isfinite(q):raise RuntimeError('NONFINITE_NUMERIC '+path.name+' '+col)
    return rows

def validate_numeric(bundle):
    out=bundle/'results'
    original={name:sha256(out/name) for name in NUMERIC if (out/name).is_file()}
    if len(original)!=len(NUMERIC):raise RuntimeError('MISSING_ORIGINAL_RESULTS')
    tables={name:read_checked_csv(out/name,n) for name,n in COUNTS.items()}
    local=tables['flow_local_horizontal_defects.csv']
    finite=tables['flow_finite_horizon_jacobi_defects.csv']
    summary=tables['flow_case_lift_summary.csv']
    numeric=tables['flow_model_trace_consistency.csv']
    cov=tables['flow_passive_covariance.csv']
    for name,rows,expected in (
        ('local',local,61),('finite',finite,13*4),('summary',summary,1)):
        counts=Counter((r['case'],r['lift']) for r in rows)
        for tag in TAGS:
            for lift in LIFTS:
                if counts[(tag,lift)]!=expected:
                    raise RuntimeError(f'CASE_LIFT_COUNT_BREACH {name} {tag} {lift} {counts[(tag,lift)]}')
    nc=Counter(r['case'] for r in numeric)
    if any(nc[tag]!=61 for tag in TAGS):raise RuntimeError('NUMERIC_CASE_COUNT_BREACH')
    fc=Counter((r['case'],float(r['h'])) for r in finite)
    expected_h={0.00875,0.0175,0.035,0.07}
    if set(h for tag,h in fc)!=expected_h:raise RuntimeError('FINITE_HORIZON_SET_BREACH')
    if any(fc[(tag,h)]!=13*6 for tag in TAGS for h in expected_h):
        raise RuntimeError('FINITE_HORIZON_COUNT_BREACH')
    if len(cov)!=48:raise RuntimeError('COVARIANCE_COUNT_BREACH')
    with np.load(out/'flow_horizontal_matrices_11d.npz',allow_pickle=False) as m:
        for tag in TAGS:
            for suffix,shape in (
                ('__local_times',(61,)),('__local_Ctrace',(61,6,11,5)),
                ('__finite_times',(13,)),('__finite_delta',(312,11,5))):
                key=tag+suffix
                if key not in m or m[key].shape!=shape:raise RuntimeError('MATRIX_SHAPE_BREACH '+key)
                if not np.all(np.isfinite(m[key])):raise RuntimeError('MATRIX_NONFINITE '+key)
            key=tag+'__lift_order'
            if key not in m or list(m[key])!=list(LIFTS):raise RuntimeError('LIFT_ORDER_BREACH '+key)
    print('RECOVERY_ROWS_AND_MATRICES_PASS',len(local),len(finite),len(summary),len(numeric),len(cov),flush=True)
    return tables,original

def make_report(tables,ancestry):
    local=tables['flow_local_horizontal_defects.csv']
    finite=tables['flow_finite_horizon_jacobi_defects.csv']
    summary=tables['flow_case_lift_summary.csv']
    numeric=tables['flow_model_trace_consistency.csv']
    covariance=tables['flow_passive_covariance.csv']
    def fmax(rows,col):return max(float(r[col]) for r in rows)
    def fmin(rows,col):return min(float(r[col]) for r in rows)
    return dict(
      version='Q550-v18.54d',n_cases=6,n_local_rows=len(local),n_finite_rows=len(finite),
      n_new_nonlinear_11d_ivps=0,n_jacobi_linear_ivps=312,
      parent_54c_replay_max_spin_error=None,
      parent_54c_replay_status='PASS during original run; exact maximum was not archived before report crash',
      max_gauge_defect=fmax(covariance,'covariance_defect'),
      max_trace_model_dynamics_residual=fmax(numeric,'trace_model_tangent_residual'),
      report_key_recovery='max_trace_model_dynamics_residual populated from archived trace_model_tangent_residual',
      max_local_model_trace_defect=fmax(local,'C_model_trace_difference'),
      min_local_model_C=fmin(summary,'mean_C_model'),
      max_local_model_C=fmax(summary,'mean_C_model'),
      max_flow_phase_obstruction=fmax(finite,'flow_induced_phase_constraint_defect'),
      max_projected_q_condition=fmax(summary,'max_q_condition'),
      decision='TRACE_CONDITIONED_JACOBI_FLOW_COMPATIBILITY_DIAGNOSTIC__INITIAL_LIFT_DEPENDENCE__NO_UNIQUE_MATERIAL_CONNECTION',
      parent=ancestry,
      recovery=dict(mode='existing_outputs_only',fix='v18.54d-report-key-fix1',
        numeric_csv_npz_unchanged=True,jacobi_ivps_repeated=0,nonlinear_ivps_repeated=0,
        original_error="KeyError: 'trace_model_dynamics_residual'"),
      limitations=[
       'The Jacobi propagator is integrated along authenticated *interpolated* Q550 trajectories; the model and interpolated tangent mismatch is reported explicitly.',
       'The external forcing phase is reconstructed from archived 10D source and is frozen under state variations.',
       'Flow-induced lifts are compatible by definition but depend on the chosen initial horizontal plane and may violate the passive material-clock convention.',
       'The norm of a vertical defect depends on the declared 11D coordinates and lift choice; it is not an invariant material torsion.',
       'All near-return windows beyond xi=25.6 are in the formal clock continuation, not independent observations.',
       'No full physical state closure, unique material lift, or holonomy certificate is claimed.',
       'The parent spin-replay maximum was checked during the original full run but not persisted before the report crash; no value is imputed.'
      ])

def recover(bundle,ancestry,*,write=True):
    tables,original=validate_numeric(bundle)
    report=make_report(tables,ancestry)
    if not write:return report
    out=bundle/'results';out.mkdir(exist_ok=True)
    report_path=out/'report.json'
    if report_path.is_file():
        existing=json.loads(report_path.read_text())
        if existing.get('decision')!=report['decision']:
            raise RuntimeError('EXISTING_REPORT_UNEXPECTED: refusing overwrite')
    report_path.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf8')
    with (out/'SCIENTIFIC_REPORT_SERVER.md').open('w',encoding='utf8') as f:
        f.write('# Q550 v18.54d — Flow-Compatible Horizontal Lifts and Jacobi Transport\n\n')
        f.write('**'+report['decision']+'**\n\n')
        f.write(f"Authenticated local nodes: {report['n_local_rows']}; finite defect rows: {report['n_finite_rows']}; independent Jacobi linear IVPs: {report['n_jacobi_linear_ivps']}. No new nonlinear physical 11D IVPs.\n\n")
        f.write('The vertical defect tests whether a selected local lift is preserved by the linearized flow. The flow-induced lift is an exact right inverse at the final time, but is conditional on the initial lift.\n\n')
        f.write(f"Max model/trace state-derivative mismatch: {report['max_trace_model_dynamics_residual']:.6g}; max local-generator difference: {report['max_local_model_trace_defect']:.6g}.\n\n")
        f.write('Any sensitivity here is a conditioned diagnostic, not a proof of a unique material horizontal connection.\n\n')
        f.write('**Recovery provenance:** six original numeric products remained unchanged; only the missing report and figures were reconstructed. The exact original parent replay maximum was not persisted before the report error.\n')
    sys.path.insert(0,str(bundle/'scripts'))
    from plot_summary import make_plots
    def numeric_rows(rows):
        return [{k:(v if k in ('case','lift') else float(v)) for k,v in row.items()} for row in rows]
    make_plots(numeric_rows(tables['flow_case_lift_summary.csv']),
               numeric_rows(tables['flow_finite_horizon_jacobi_defects.csv']),out)
    for name,digest in original.items():
        if sha256(out/name)!=digest:raise RuntimeError('ORIGINAL_NUMERIC_DATA_MUTATED '+name)
    print('V1854D_REPORT_KEY_RECOVERED',report['max_trace_model_dynamics_residual'],flush=True)
    print('V1854D_ORIGINAL_NUMERIC_HASHES_UNCHANGED',len(original),flush=True)
    return report

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--bundle-root',type=Path,required=True)
    args=ap.parse_args()
    b=args.bundle_root.resolve()
    if not (b/'SOURCE_MANIFEST.json').is_file():raise RuntimeError('ORIGINAL_V1854D_BUNDLE_NOT_FOUND '+str(b))
    sys.path.insert(0,str(b/'scripts'))
    from run_audit import stage_parent
    with ExitStack() as stack:
        *_,ancestry=stage_parent(stack)
        report=recover(b,ancestry)
    if report['n_local_rows']!=2196 or report['n_finite_rows']!=1872:raise RuntimeError('RECOVERY_INCOMPLETE')
    print('V1854D_RECOVERY_REPORT_COMPLETE',flush=True)

if __name__=='__main__':main()
