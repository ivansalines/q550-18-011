#!/usr/bin/env python3
"""Authenticate h-r1 sendback, then its authentic nested h -> g -> ... chain.
Never substitute a source from the server working directory.
"""
from pathlib import Path
from contextlib import ExitStack
import importlib.util,sys,json,zipfile,hashlib,tempfile,shutil,csv
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())

def sha_stream(fp):
    h=hashlib.sha256()
    for part in iter(lambda:fp.read(2**20),b''):h.update(part)
    return h.hexdigest()

def authenticated_parent(stack,light=False):
    zip_path=ROOT/'inputs'/CFG['parent_r1_filename']
    with zip_path.open('rb') as fp:
        if sha_stream(fp)!=CFG['parent_r1_sha256']:raise RuntimeError('PARENT_HR1_ZIP_SHA_FAILURE')
    with zipfile.ZipFile(zip_path) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('PARENT_HR1_BAD_ZIP_CRC '+bad)
        roots={x.split('/')[0] for x in z.namelist() if '/' in x}
        if len(roots)!=1:raise RuntimeError('PARENT_HR1_ROOT_COUNT')
        pref=roots.pop()+'/'
        totals={}
        for manifest in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
            d=json.loads(z.read(pref+manifest))['files'];totals[manifest]=len(d)
            for rel,want in d.items():
                if '..' in Path(rel).parts or Path(rel).is_absolute():raise RuntimeError('UNSAFE_PATH_IN_PARENT')
                with z.open(pref+rel) as fp:
                    if sha_stream(fp)!=want:raise RuntimeError('PARENT_HR1_FILE_SHA_FAILURE '+rel)
        if totals!={'SOURCE_MANIFEST.json':15,'OUTPUT_MANIFEST.json':12}:
            raise RuntimeError('PARENT_HR1_COUNTS '+str(totals))
        report=json.loads(z.read(pref+'results/report.json'))
        if report.get('n_physical_nodes')!=108 or report.get('n_finite_rows_reused')!=2688:
            raise RuntimeError('PARENT_HR1_REPORT_BAD_CARDINALITY')
        print('AUTHENTIC_V1854HR1_PARENT_PASS',totals,flush=True)
        if light:return {'parent_r1':totals,'r1_report':report}
        tmp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='Q550_v1854i_hr1_')))/pref.rstrip('/')
        needed=['inputs_config.json','scripts/parent_h.py','scripts/clock_gradient_r1.py',
           'inputs/v18_54h_authenticated_server_sendback.zip',
           'results/physical_window_xi_gradient_fd_nodes.csv',
           'results/physical_window_corrected_bounded_selection.csv']
        for rel in needed:
            dst=tmp/rel;dst.parent.mkdir(parents=True,exist_ok=True)
            with z.open(pref+rel) as fi, dst.open('wb') as fo:shutil.copyfileobj(fi,fo,2**20)
        spec=importlib.util.spec_from_file_location('q550_v1854i_authentic_hr1_parent_h',tmp/'scripts/parent_h.py')
        mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
        p=mod.parent(stack)
        with (tmp/'results/physical_window_xi_gradient_fd_nodes.csv').open(newline='') as f:
            p['r1_nodes']=list(csv.DictReader(f))
        with (tmp/'results/physical_window_corrected_bounded_selection.csv').open(newline='') as f:
            p['r1_selection']=list(csv.DictReader(f))
        p['r1_report']=report
        p['ancestor']={'parent_r1':totals,**p['ancestor']}
        return p
