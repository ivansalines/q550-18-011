#!/usr/bin/env python3
"""Q550 v18.54j Fix1: deterministic, source-authenticated, non-destructive scalar extraction patch.

Only modifies trajectory_j.py in a fresh sibling copy of the original bundle.
Preserves all original files, including the 95MB authenticated v18.54i Fix1 ancestor.
"""
import hashlib, json, shutil, sys, pathlib

HERE=pathlib.Path(__file__).resolve().parent
BASE='q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_bundle'
FIXED='q550_clock_curvature_localization_trajectory_persistence_global_selection_obstruction_v18_54j_fix1_bundle'
OLD='if abs(float(E@A@E.T))>1e-9:raise RuntimeError(\'UNSUPPORTED_EXPLICIT_CLOCK_FEEDBACK\')'
NEW='if abs(float((E@A@E.T).item()))>1e-9:raise RuntimeError(\'UNSUPPORTED_EXPLICIT_CLOCK_FEEDBACK\')'

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def manifest_check(root):
    d=json.loads((root/'SOURCE_MANIFEST.json').read_text())
    for rel,digest in d['files'].items():
        q=pathlib.Path(rel)
        if q.is_absolute() or '..' in q.parts:raise RuntimeError('INVALID_MANIFEST_PATH '+rel)
        p=root/q
        if not p.is_file() or sha(p)!=digest:raise RuntimeError('SOURCE_MANIFEST_FAILED '+rel)
    return d

def main():
    patch_manifest=json.loads((HERE/'PATCH_MANIFEST.json').read_text())['files']
    for name,digest in patch_manifest.items():
        if sha(HERE/name)!=digest:raise RuntimeError('FIX1_PATCH_MANIFEST_FAILURE '+name)
    print('V1854J_FIX1_PATCH_MANIFEST_PASS',len(patch_manifest),'files',flush=True)
    parent=HERE.parent
    original=parent/BASE
    fixed=parent/FIXED
    if not original.is_dir():raise RuntimeError('ORIGINAL_BUNDLE_DIRECTORY_REQUIRED '+str(original))
    om=manifest_check(original)
    if len(om['files'])!=18:raise RuntimeError('ORIGINAL_SOURCE_COUNT_UNEXPECTED')
    src=original/'scripts/trajectory_j.py'
    data=src.read_text()
    if data.count(OLD)!=1:raise RuntimeError('ORIGINAL_SCALAR_CALL_NOT_UNIQUE')
    if fixed.exists():
        # Fail closed on pre-existing directory rather than accidentally overwriting an audit.
        fixed_manifest=manifest_check(fixed)
        if fixed_manifest.get('version')!='Q550-v18.54j-fix1':raise RuntimeError('FIX1_EXISTING_DIRECTORY_NOT_OURS')
        if NEW not in (fixed/'scripts/trajectory_j.py').read_text():raise RuntimeError('FIX1_NOT_PATCHED')
        print('V1854J_FIX1_ALREADY_STAGED_VERIFIED',len(fixed_manifest['files']),flush=True)
        return
    shutil.copytree(original,fixed)
    (fixed/'scripts/trajectory_j.py').write_text(data.replace(OLD,NEW))
    (fixed/'FIX1_PARENT_SOURCE_MANIFEST.json').write_bytes((original/'SOURCE_MANIFEST.json').read_bytes())
    (fixed/'FIX1_CHANGELOG.md').write_text('''# Q550 v18.54j Fix1: NumPy 1x1 scalar extraction\n\n- Original directory is preserved unchanged.\n- Original 18/18 source manifest is authenticated before cloning.\n- Exactly one line changes: `float(E@A@E.T)` becomes `float((E@A@E.T).item())`.\n- Both arrays are 1x1 and the mathematical test `|E A E^T| <= 1e-9` is unchanged.\n- Original authenticated v18.54i Fix1 ancestor stays byte-identical.\n- Input config, source algorithm, plots, packaging, output scientific definitions and thresholds are unchanged.\n- Added a regression test for scalar extraction and source identity.\n- Full-scale scientific run still belongs on the research server.\n''')
    (fixed/'tests/test_numpy_scalar_fix1.py').write_text('''#!/usr/bin/env python3\n"""NumPy >=2 regression: E@A@E.T gives a 1x1 ndarray, not a scalar."""\nfrom pathlib import Path\nimport numpy as np\nroot=Path(__file__).resolve().parents[1]\nE=np.zeros((1,11));E[0,10]=1.\nA=np.zeros((11,11));A[10,10]=3e-11\na=E@A@E.T\nassert a.shape==(1,1)\nassert abs(float(a.item())-3e-11)<1e-20\nscript=(root/'scripts/trajectory_j.py').read_text()\nassert 'float((E@A@E.T).item())' in script\nassert 'float(E@A@E.T)' not in script\nprint('V1854J_FIX1_NUMPY_1X1_SCALAR_REGRESSION_PASS')\n''')
    # Guard against accidental modification of other source bytes.
    for rel,digest in om['files'].items():
        if rel!='scripts/trajectory_j.py' and sha(fixed/rel)!=digest:
            raise RuntimeError('UNEXPECTED_SOURCE_EDIT '+rel)
    man_files={rel:sha(fixed/rel) for rel in om['files']}
    for rel in ('FIX1_PARENT_SOURCE_MANIFEST.json','FIX1_CHANGELOG.md','tests/test_numpy_scalar_fix1.py'):
        man_files[rel]=sha(fixed/rel)
    (fixed/'SOURCE_MANIFEST.json').write_text(json.dumps({'version':'Q550-v18.54j-fix1','parent_version':'Q550-v18.54j','files':dict(sorted(man_files.items()))},indent=2)+'\n')
    manifest_check(fixed)
    print('V1854J_FIX1_STAGE_COMPLETE',len(man_files),'sources; parent intact',flush=True)

if __name__=='__main__':main()
