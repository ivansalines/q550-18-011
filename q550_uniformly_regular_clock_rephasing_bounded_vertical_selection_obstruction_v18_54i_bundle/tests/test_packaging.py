#!/usr/bin/env python3
"""End-to-end synthetic sendback CRC, source/output SHA, and path check."""
import sys,tempfile,json,csv,hashlib,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_sendback import package,REQUIRED,sha
with tempfile.TemporaryDirectory(prefix='v1854i_zip_test_') as x:
    root=Path(x)/'synthetic_v1854i_bundle';(root/'results').mkdir(parents=True)
    (root/'script.py').write_text('print("synthetic")\n')
    (root/'SOURCE_MANIFEST.json').write_text(json.dumps({'files':{'script.py':sha(root/'script.py')}}))
    for f in REQUIRED:
        p=root/'results'/f;p.write_bytes(b'fake synthetic data\n')
    dest=package(root,expected=False)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(REQUIRED)+3
        assert all(n.startswith(root.name+'/') for n in z.namelist())
        out=json.loads(z.read(root.name+'/OUTPUT_MANIFEST.json'))['files']
        for rel,digest in out.items():
            assert hashlib.sha256(z.read(root.name+'/'+rel)).hexdigest()==digest
    print('SYNTHETIC_COMPLETE_PACKAGE_CRC_MANIFEST_PASS',flush=True)
