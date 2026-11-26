#!/usr/bin/env python3
"""Authenticate the original v18.54g server sendback; recover its exact f/e/d/z ancestry.
Never replace authenticated inputs with similar-named files from a server workspace.
"""
from __future__ import annotations
import csv,hashlib,importlib.util,json,shutil,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
def sha_stream(f):
 h=hashlib.sha256()
 for block in iter(lambda:f.read(2**20),b''): h.update(block)
 return h.hexdigest()
def load_parent_g(stack,light=False):
 fn=ROOT/'inputs'/CFG['parent_g_filename']
 with fn.open('rb') as f: actual=sha_stream(f)
 if actual!=CFG['parent_g_sha256']:raise RuntimeError('PARENT_G_ZIP_SHA256_MISMATCH')
 with zipfile.ZipFile(fn) as z:
  bad=z.testzip()
  if bad:raise RuntimeError('PARENT_G_ZIP_CRC_FAIL '+bad)
  roots={p.split('/')[0] for p in z.namelist() if '/' in p}
  if len(roots)!=1:raise RuntimeError('PARENT_G_ROOT_AMBIGUOUS')
  pref=next(iter(roots))+'/'
  counts={}
  for name in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
   doc=json.loads(z.read(pref+name))['files'];counts[name]=len(doc)
   for rel,expected in doc.items():
    if rel.startswith('/') or '..' in Path(rel).parts:raise RuntimeError('UNSAFE_ARCHIVE_PATH')
    with z.open(pref+rel) as source: got=sha_stream(source)
    if got!=expected:raise RuntimeError('PARENT_G_FILE_SHA_FAIL '+rel)
  if counts!={'SOURCE_MANIFEST.json':15,'OUTPUT_MANIFEST.json':10}:
   raise RuntimeError('PARENT_G_MANIFEST_CARDINALITY '+str(counts))
  report=json.loads(z.read(pref+'results/report.json'))
  if any((report.get('n_cases')!=6,report.get('n_physical_local_nodes')!=108,
          report.get('n_rephasing_rows')!=1620,report.get('n_finite_rephasing_rows')!=840)):
   raise RuntimeError('PARENT_G_REPORT_CARDINALITY')
  print('AUTHENTIC_V1854G_PARENT_PASS',counts,flush=True)
  if light:return dict(g_report=report,ancestor={'parent_g':counts})
  tmp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_1854h_g_')))/next(iter(roots))
  needed={'inputs_config.json','scripts/parent_f.py','scripts/clock_rephasing.py','inputs/v18_54f_fix1_authenticated_server_sendback.zip',
          'results/physical_window_clock_rephasing_nodes.csv','results/physical_window_rephasing_finite_jacobi.csv','results/physical_window_rephasing_baseline_replay.csv','results/physical_window_rephasing_matrices.npz'}
  for rel in sorted(needed):
   out=tmp/rel;out.parent.mkdir(parents=True,exist_ok=True)
   with z.open(pref+rel) as fi,out.open('wb') as fo:shutil.copyfileobj(fi,fo,2**20)
 spec=importlib.util.spec_from_file_location('q550_1854h_verified_g_parent_f',tmp/'scripts/parent_f.py')
 mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
 p=mod.parent(stack)
 with (tmp/'results/physical_window_clock_rephasing_nodes.csv').open(newline='') as f:gr=list(csv.DictReader(f))
 with (tmp/'results/physical_window_rephasing_finite_jacobi.csv').open(newline='') as f:gf=list(csv.DictReader(f))
 with (tmp/'results/physical_window_rephasing_baseline_replay.csv').open(newline='') as f:gb=list(csv.DictReader(f))
 with np.load(tmp/'results/physical_window_rephasing_matrices.npz',allow_pickle=False) as z:gm={k:np.array(z[k]) for k in z.files}
 if len(gr)!=1620 or len(gf)!=840 or len(gb)!=108:raise RuntimeError('PARENT_G_ROWS_MISMATCH')
 p.update(g_report=report,g_rows=gr,g_finite=gf,g_baseline=gb,g_matrices=gm,
          ancestor={'parent_g':counts,**p['ancestor']})
 return p
