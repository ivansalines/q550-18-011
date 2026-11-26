#!/usr/bin/env python3
"""Regression test for directory, Path joining and ZIP CRC/hash packaging."""
import pathlib,subprocess,tempfile,json,hashlib,zipfile,shutil
base=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='Q550_v1854a_package_test_') as temp:
    root=pathlib.Path(temp)/base.name
    (root/'scripts').mkdir(parents=True)
    (root/'results').mkdir()
    (root/'results'/'report.json').write_text('{"scientific_decision":"SYNTHETIC_ONLY"}\n')
    (root/'results'/'test.csv').write_text('x,y\n1,2\n')
    shutil.copy2(base/'scripts/package_sendback.py',root/'scripts/package_sendback.py')
    result=subprocess.run(['python3',str(root/'scripts/package_sendback.py')],text=True,capture_output=True)
    assert result.returncode==0,(result.stdout,result.stderr)
    with zipfile.ZipFile(root.with_name(root.name+'_server_sendback.zip')) as z:
        assert z.testzip() is None
        files=json.loads(z.read(root.name+'/OUTPUT_MANIFEST.json'))['files']
        assert len(files)==2
        for p,digest in files.items():
            assert hashlib.sha256(z.read(root.name+'/'+p)).hexdigest()==digest
print('SYNTHETIC_SENDBACK_PACKAGING_PASS')
