#!/usr/bin/env python3
"""Non-destructive, SHA-checked NumPy scalar compatibility patch for Q550 v18.54i.

Creates an independently manifested fix1 copy and leaves the original source folder
byte-for-byte unchanged. No model equation or archival trajectory is altered.
"""
from pathlib import Path
import os,hashlib,json,shutil,sys,tempfile

OLD = 'q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_bundle'
NEW = 'q550_uniformly_regular_clock_rephasing_bounded_vertical_selection_obstruction_v18_54i_fix1_bundle'
SOURCE_MANIFEST_SHA = '58d7f08916d598cb083d470a3504e129eacc2a6ab06a777bb96ae16fdb73f196'
ORIGINAL_GEOMETRY_SHA = '5ebc710e0710cdea68c481237520d9305f64049e55c7a9cf2edde08dc171b32d'
ORIGINAL_RUN_SHA = 'cadd6a4e1322b587e689d21443748059c10c9577c170bf7b158eb0e034a92beb'
ORIGINAL_ZIP_SHA = '2ce44ac7453d777bd366f67eba7f23ed250710f1209ecd64c035f93068927c8b'

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def apply(workspace):
    workspace=Path(workspace).resolve()
    original=workspace/OLD;target=workspace/NEW
    if not original.is_dir():raise RuntimeError('ORIGINAL_V1854I_DIRECTORY_NOT_FOUND '+str(original))
    if target.exists():raise RuntimeError('FIX1_TARGET_ALREADY_EXISTS_NOT_OVERWRITTEN '+str(target))
    manifest=original/'SOURCE_MANIFEST.json'
    if sha(manifest)!=SOURCE_MANIFEST_SHA:raise RuntimeError('UNEXPECTED_ORIGINAL_SOURCE_MANIFEST')
    source=json.loads(manifest.read_text(encoding='utf8'))['files']
    for rel,want in source.items():
        item=original/rel
        if not item.is_file() or sha(item)!=want:raise RuntimeError('ORIGINAL_SOURCE_HASH_MISMATCH '+rel)
    if sha(original/'scripts/geometry_i.py')!=ORIGINAL_GEOMETRY_SHA:
        raise RuntimeError('ORIGINAL_GEOMETRY_NOT_RECOGNIZED')
    if sha(original/'scripts/run_on_server.sh')!=ORIGINAL_RUN_SHA:
        raise RuntimeError('ORIGINAL_LAUNCHER_NOT_RECOGNIZED')
    # Secure temporary sibling destination; rename only on successful validation.
    with tempfile.TemporaryDirectory(prefix='.v1854i_fix1_staging_',dir=workspace) as td:
        tmp=Path(td)/NEW
        tmp.mkdir()
        for rel in source:
            src=original/rel;dst=tmp/rel
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dst)
        old=(tmp/'scripts/geometry_i.py').read_text(encoding='utf8')
        replacement={
          'clock_rate=float(s+float(a@u))':
          'clock_rate=float(s+(a@u).item())',
          'return float(rhs[10]+a@(tangent.config_jacobian(zz,mx)@rhs))':
          'return float(rhs[10]+(a@(tangent.config_jacobian(zz,mx)@rhs)).item())',
        }
        new=old
        for k,v in replacement.items():
            if new.count(k)!=1:raise RuntimeError('PATCH_ANCHOR_NOT_UNIQUE '+k)
            new=new.replace(k,v)
        (tmp/'scripts/geometry_i.py').write_text(new,encoding='utf8')
        launch=(tmp/'scripts/run_on_server.sh').read_text(encoding='utf8')
        anchor='"$PY" "$ROOT/tests/test_synthetic.py"'
        if launch.count(anchor)!=1:raise RuntimeError('LAUNCHER_ANCHOR_NOT_UNIQUE')
        launch=launch.replace(anchor,anchor+'\n"$PY" "$ROOT/tests/test_numpy_scalar_regression.py"')
        (tmp/'scripts/run_on_server.sh').write_text(launch,encoding='utf8')
        # Restore launcher's executable permission (write_text keeps existing mode).
        regression=(tmp/'tests/test_numpy_scalar_regression.py')
        regression.write_text((Path(__file__).resolve().parent/'test_numpy_scalar_regression.py').read_text(encoding='utf8'),encoding='utf8')
        changes=(tmp/'FIX1_CHANGELOG.md')
        changes.write_text("""# Q550 v18.54i — NumPy Scalar Fix1\n\nOriginal ancestor remains byte-exact and is checked against its SOURCE_MANIFEST.\n\nTwo pure scalar conversions in scripts/geometry_i.py were changed:\n\n- `float(a@u)` -> `(a@u).item()` inside `clock_rate`.\n- `float(rhs[10] + a@(...))` -> `float(rhs[10] + (a@(...)).item())` in the independent finite-difference clock-rate evaluation.\n\nNo Jacobian, equation, parameter, sample, or curve was changed. New regression test exercises both branches. Only scripts/geometry_i.py and scripts/run_on_server.sh differ from the original; the latter adds one test line. New artifacts are FIX1_CHANGELOG.md and tests/test_numpy_scalar_regression.py.\n""",encoding='utf8')
        record={'fix':'v18.54i_numpy_scalar_fix1','original_zip_sha256':ORIGINAL_ZIP_SHA,
               'original_source_manifest_sha256':SOURCE_MANIFEST_SHA,
               'original_geometry_sha256':ORIGINAL_GEOMETRY_SHA,
               'patched_geometry_sha256':sha(tmp/'scripts/geometry_i.py'),
               'original_launcher_sha256':ORIGINAL_RUN_SHA,
               'patched_launcher_sha256':sha(tmp/'scripts/run_on_server.sh'),
               'preserves_original':True,'new_nonlinear_integrations':0,
               'modified_files':['scripts/geometry_i.py','scripts/run_on_server.sh'],
               'added_files':['tests/test_numpy_scalar_regression.py','FIX1_CHANGELOG.md','PATCH_RECORD.json']}
        (tmp/'PATCH_RECORD.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
        files=sorted(set(source)|{'tests/test_numpy_scalar_regression.py','FIX1_CHANGELOG.md','PATCH_RECORD.json'})
        new_source={'files':{rel:sha(tmp/rel) for rel in files}}
        (tmp/'SOURCE_MANIFEST.json').write_text(json.dumps(new_source,indent=2)+'\n',encoding='utf8')
        # Cryptographic post-patch checks, including that the nested ancestor is unchanged.
        if new_source['files']['inputs/v18_54h_r1_authenticated_server_sendback.zip']!=source['inputs/v18_54h_r1_authenticated_server_sendback.zip']:
            raise RuntimeError('PARENT_BYTE_DRIFT')
        for rel,want in new_source['files'].items():
            if sha(tmp/rel)!=want:raise RuntimeError('PATCHED_SOURCE_HASH_MISMATCH '+rel)
        tmp.rename(target)
    # Original remains intact even after moving the staged copy.
    if sha(original/'SOURCE_MANIFEST.json')!=SOURCE_MANIFEST_SHA or sha(original/'scripts/geometry_i.py')!=ORIGINAL_GEOMETRY_SHA:
        raise RuntimeError('ORIGINAL_CHANGED_UNEXPECTEDLY')
    print('V1854I_FIX1_APPLIED',len(new_source['files']),'sources',flush=True)
    print('V1854I_ORIGINAL_UNCHANGED',flush=True)
    print('FIX1_ROOT',target,flush=True)
    return target

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: python3 apply_fix1.py /root/elab1/hysteresis')
    apply(sys.argv[1])
