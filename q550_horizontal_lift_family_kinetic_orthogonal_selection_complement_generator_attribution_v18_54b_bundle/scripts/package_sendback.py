#!/usr/bin/env python3
"""Package existing results without recomputing physics. Check zip CRC and SHA."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
required=['report.json','horizontal_lift_family_summary.csv','kinetic_state_metric_selection.csv',
 'finite_lag_alpha_scaling.csv','analytic_lift_family_b0_matrices.npz']
for name in required:
 if not (OUT/name).is_file():raise RuntimeError('MISSING_REQUIRED_RESULT '+name)
files={}
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='OUTPUT_MANIFEST.json':
  with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  files[str(p.relative_to(ROOT))]=h
(ROOT/'OUTPUT_MANIFEST.json').write_text(json.dumps(dict(files=files),indent=2)+'\n')
output=ROOT.with_name(ROOT.name+'_server_sendback.zip')
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(ROOT.rglob('*')):
  if p.is_file() and p!=output and '__pycache__' not in p.parts:
   z.write(p,str(Path(ROOT.name)/p.relative_to(ROOT)),compress_type=zipfile.ZIP_STORED if p.suffix=='.zip' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(output) as z:
 bad=z.testzip()
 if bad:raise RuntimeError('SENDBACK_CRC_FAILURE '+bad)
 for rel,digest in files.items():
  if hashlib.sha256(z.read(ROOT.name+'/'+rel)).hexdigest()!=digest:
   raise RuntimeError('SENDBACK_OUTPUT_HASH_FAILURE '+rel)
print('V1854B_SENDBACK_PACKAGED',output.name,'OUTPUTS',len(files),flush=True)
