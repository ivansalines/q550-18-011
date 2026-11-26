from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
for name,want in json.loads((root/'PATCH_MANIFEST.json').read_text())['files'].items():
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==want,name
print('PATCH_MANIFEST_PASS')
