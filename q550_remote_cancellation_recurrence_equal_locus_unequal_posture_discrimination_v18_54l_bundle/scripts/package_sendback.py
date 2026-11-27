#!/usr/bin/env python3
from pathlib import Path
import zipfile,hashlib,json
root=Path(__file__).resolve().parents[1]
outs=sorted(p for p in (root/'results').rglob('*') if p.is_file())
files={str(p.relative_to(root)):hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in outs}
(root/'OUTPUT_MANIFEST.json').write_text(json.dumps({'version':'v18.54l','files':files},indent=2)+'\n')
target=root.parent/(root.name+'_server_sendback.zip')
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(list((root/'scripts').glob('*.py'))+list((root/'scripts').glob('*.sh'))+list((root/'results').glob('*'))+[root/'SOURCE_MANIFEST.json',root/'OUTPUT_MANIFEST.json',root/'README.md',root/'SCIENTIFIC_DECISION_RULES.md',root/'parent_provenance.json']):
  if p.is_file():z.write(p,arcname=str(Path(root.name)/p.relative_to(root)))
print('V1854L_SENDBACK',target)
