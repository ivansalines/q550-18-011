#!/usr/bin/env python3
"""Authenticate original h sendback and reconstruct the historical f-e-d-... chain.
Original h data and scripts stay byte-identical and are never overwritten.
"""
from __future__ import annotations
import csv,hashlib,importlib.util,json,shutil,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'inputs_config.json').read_text())
def hash_file(f):
 h=hashlib.sha256()
 for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def parent(stack,light=False):
 fn=ROOT/'inputs'/CFG['parent_h_filename']
 with fn.open('rb') as f:got=hash_file(f)
 if got!=CFG['parent_h_sha256']:raise RuntimeError('PARENT_H_ARCHIVE_SHA_MISMATCH')
 with zipfile.ZipFile(fn) as z:
  if z.testzip():raise RuntimeError('PARENT_H_BAD_CRC')
  roots={n.split('/')[0] for n in z.namelist() if '/' in n}
  if len(roots)!=1:raise RuntimeError('PARENT_H_ROOT_AMBIGUOUS')
  prefix=roots.pop()+'/'
  counts={}
  for name in ('SOURCE_MANIFEST.json','OUTPUT_MANIFEST.json'):
   files=json.loads(z.read(prefix+name))['files'];counts[name]=len(files)
   for rel,expected in files.items():
    if rel.startswith('/') or '..' in Path(rel).parts:raise RuntimeError('PARENT_H_UNSAFE_PATH')
    with z.open(prefix+rel) as fp:
     if hash_file(fp)!=expected:raise RuntimeError('PARENT_H_SHA_MISMATCH '+rel)
  if counts!={'SOURCE_MANIFEST.json':16,'OUTPUT_MANIFEST.json':11}:
   raise RuntimeError('PARENT_H_MANIFEST_COUNTS '+str(counts))
  report=json.loads(z.read(prefix+'results/report.json'))
  checks={'n_cases':6,'n_physical_local_nodes':108,'n_tilt_selection_rows':3024,
   'n_bounded_cap_rows':12096,'n_finite_refinement_rows':2688,'n_finite_extrapolations':168,
   'n_new_linear_jacobi_ivps':84}
  for k,v in checks.items():
   if report.get(k)!=v:raise RuntimeError('PARENT_H_REPORT_COUNTS '+k)
  print('AUTHENTIC_V1854H_PARENT_PASS',counts,flush=True)
  if light:return dict(ancestor={'parent_h':counts},h_report=report)
  needed=['inputs_config.json','scripts/parent_g.py','scripts/clock_rephasing_v1854g_frozen.py',
    'scripts/clock_tilt_h.py','inputs/v18_54g_authenticated_server_sendback.zip',
    'results/report.json',
    'results/physical_window_bounded_clock_tilt_selection.csv',
    'results/physical_window_cap_constrained_clock_residuals.csv',
    'results/physical_window_clock_monotonicity.csv',
    'results/physical_window_jacobi_horizon_refinement.csv',
    'results/physical_window_finite_extrapolation.csv',
    'results/physical_window_case_summary.csv']
  tmp=Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='q550_1854hr1_h_')))/prefix.rstrip('/')
  for rel in needed:
   dst=tmp/rel;dst.parent.mkdir(parents=True,exist_ok=True)
   with z.open(prefix+rel) as src,dst.open('wb') as out:shutil.copyfileobj(src,out,2**20)
 spec=importlib.util.spec_from_file_location('q550_1854hr1_unique_original_h_parent_g',tmp/'scripts/parent_g.py')
 mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
 chain=mod.load_parent_g(stack)
 def csvrows(rel):
  with (tmp/'results'/rel).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
 hsel=csvrows('physical_window_bounded_clock_tilt_selection.csv')
 hbound=csvrows('physical_window_cap_constrained_clock_residuals.csv')
 hmono=csvrows('physical_window_clock_monotonicity.csv')
 hfin=csvrows('physical_window_jacobi_horizon_refinement.csv')
 hfit=csvrows('physical_window_finite_extrapolation.csv')
 if tuple(map(len,(hsel,hbound,hmono,hfin,hfit)))!=(3024,12096,774,2688,168):
  raise RuntimeError('PARENT_H_CSV_COUNTS')
 chain.update(h_selection=hsel,h_bounded=hbound,h_monotonic=hmono,h_finite=hfin,h_fit=hfit,
              h_report=report,ancestor={'parent_h':counts,**chain['ancestor']})
 return chain
