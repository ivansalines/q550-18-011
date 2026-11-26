#!/usr/bin/env python3
"""End-to-end synthetic regression reproducing ancestor plot module shadowing.

No physical Q550 IVPs; uses controlled synthetic data to validate packaging.
"""
import csv, hashlib, importlib.util, json, shutil, sys, tempfile, zipfile
from pathlib import Path
import numpy as np
PATCH=Path(__file__).resolve().parents[1]
ORIG='q550_passive_clock_rephasing_rigidity_dynamical_clock_definition_v18_54g_bundle'

def writecsv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def make_fixture(root):
    src=PATCH/'fixtures'
    (root/'scripts').mkdir(parents=True)
    (root/'results').mkdir()
    for n in ('plot_summary.py','package_sendback.py','verify_manifest.py'):
        shutil.copyfile(src/n,root/'scripts'/n)
    manifest={}
    for i in range(12):
        rel=f'inputs/synthetic_{i:02}.txt';p=root/rel;p.parent.mkdir(exist_ok=True);p.write_text(f'SYNTHETIC_FIXTURE_{i}\n')
        manifest[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
    for n in ('plot_summary.py','package_sendback.py','verify_manifest.py'):
        p=root/'scripts'/n;manifest[f'scripts/{n}']=hashlib.sha256(p.read_bytes()).hexdigest()
    (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':manifest}))
    cases=[f'case_{i}' for i in range(6)]
    variants=[('passive_identity','strict_passive'),('passive_scale_2','strict_passive'),('passive_scale_0p5','strict_passive')]
    for q in (1,5):
        for pref in ('m','p'):
            for mag in ('0p001','0p01','0p1'):
                variants.append((f'tilt_q{q}_{pref}{mag}','state_mixed_counterfactual'))
    rows=[];local=[];summaries=[];finite=[];matrices={}
    for case in cases:
        times=np.linspace(13.05,25.35,18)
        matrices[case+'__physical_xi']=times
        matrices[case+'__clock_original_source_rows']=np.tile(np.array([0,0,0,0,-3.4]),(18,1))
        matrices[case+'__DVN_singular_values']=np.ones((18,5))
        for t in times:
            local.append(dict(case=case,xi=t,parent_f_source_norm=3.4,domain='physical_window_only'))
            for v,cls in variants:
                beta=float(v.split('_')[-1][1:].replace('p','.')) if cls=='state_mixed_counterfactual' else 0
                rows.append(dict(case=case,xi=t,variant=v,clock_class=cls,rank_clock_vertical=0 if cls=='strict_passive' else 1,clock_vertical_control_fro=beta, min_vertical_correction_norm=0 if cls=='strict_passive' else 3.4/max(beta,1e-9),domain='physical_window_only'))
        for v,cls in variants:
            summaries.append(dict(case=case,variant=v,clock_class=cls,domain='physical_window_only'))
        for i in range(28):
            t=13.05+.05*i
            for v in ['passive_identity','passive_scale_2','tilt_q1_p0p01','tilt_q5_p0p01','tilt_q5_p0p1']:
                finite.append(dict(case=case,xi=t,xi_end=t+.07,h=.07 if i%2 else .035,variant=v,finite_to_local_error=.00001+i*.000001,domain='physical_window_only'))
    out=root/'results'
    writecsv(out/'physical_window_clock_rephasing_nodes.csv',rows)
    writecsv(out/'physical_window_clock_rephasing_case_summary.csv',summaries)
    writecsv(out/'physical_window_rephasing_baseline_replay.csv',local)
    writecsv(out/'physical_window_rephasing_finite_jacobi.csv',finite)
    np.savez_compressed(out/'physical_window_rephasing_matrices.npz',**matrices)
    rep=dict(version='Q550-v18.54g',decision='SYNTHETIC_ONLY',n_cases=6,
             n_physical_local_nodes=108,n_rephasing_rows=1620,n_case_summary_rows=90,
             n_finite_rephasing_rows=840,n_reused_jacobi_maps=168,
             n_new_jacobi_ivps=0,n_new_nonlinear_ivps=0,
             n_strict_passive_tests=324,n_state_mixed_counterfactual_tests=1296,
             strict_passive_rank_zero_all=True,state_mixed_rank_one_all=True,
             physical_window_end=25.42,max_original_clock_covariance_error=1e-15,
             max_coordinate_covariance_error=1e-15)
    (out/'report.json').write_text(json.dumps(rep))


def run():
    modfile=PATCH/'scripts/recover_existing_results.py'
    spec=importlib.util.spec_from_file_location('recovery_module_for_test',modfile)
    rec=importlib.util.module_from_spec(spec);spec.loader.exec_module(rec)
    with tempfile.TemporaryDirectory(prefix='q550_v1854g_recovery_synthetic_') as temp:
        root=Path(temp)/ORIG;make_fixture(root)
        verified=rec.verify_saved(root)
        # Simulate misleading cached ancestor module; correct local plotter must win.
        p=type(sys)('plot_summary')
        p.plot=lambda a,b,c:None
        previous=sys.modules.get('plot_summary')
        sys.modules['plot_summary']=p
        try:sendback=rec.regenerate(root,verified)
        finally:
            if previous is None:sys.modules.pop('plot_summary',None)
            else:sys.modules['plot_summary']=previous
        assert sendback.is_file() and sendback.stat().st_size>0
        with zipfile.ZipFile(sendback) as z:
            assert z.testzip() is None
            assert 'SYNTHETIC_ONLY' in z.read(ORIG+'/results/report.json').decode()
            assert z.read(ORIG+'/results/SCIENTIFIC_REPORT_SERVER.md').startswith(b'# Q550')
        for f in ['clock_rephasing_vertical_control.png','clock_rephasing_correction_singularity.png','clock_rephasing_finite_jacobi.png']:
            assert (root/'results'/f).is_file()
        # A missing numerical row must fail closed, never manufacture physical data.
        file=root/'results/physical_window_clock_rephasing_nodes.csv'
        items=file.read_text().splitlines()
        file.write_text('\n'.join(items[:-1])+'\n')
        try:rec.verify_saved(root)
        except RuntimeError as e:
            assert 'RECOVERY_CARDINALITY' in str(e)
        else:raise AssertionError('truncated results incorrectly accepted')
    print('V1854G_SYNTHETIC_COMPLETE_RECOVERY_AND_NEGATIVE_TEST_PASS',flush=True)

if __name__=='__main__':run()
