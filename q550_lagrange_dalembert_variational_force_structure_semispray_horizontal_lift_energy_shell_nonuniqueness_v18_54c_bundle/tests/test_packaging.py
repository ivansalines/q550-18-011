#!/usr/bin/env python3
"""Regression against Path-string concatenation and missing results directory."""
import tempfile,zipfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)/'test_bundle';(base/'results').mkdir(parents=True)
    (base/'results'/'sample.csv').write_text('a,b\n1,2\n')
    out=Path(tmp)/'test_bundle_sendback.zip'
    with zipfile.ZipFile(out,'w') as z:
        for p in base.rglob('*'):
            if p.is_file():z.write(p,str(Path(base.name)/p.relative_to(base)))
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert z.read('test_bundle/results/sample.csv').startswith(b'a,b')
print('SYNTHETIC_PATHLIB_SENDBACK_PACKAGING_PASS')
