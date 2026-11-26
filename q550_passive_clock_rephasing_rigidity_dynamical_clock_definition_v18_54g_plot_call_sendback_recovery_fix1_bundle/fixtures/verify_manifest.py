#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parents[1]

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as fd:
        for b in iter(lambda:fd.read(2**20),b''):h.update(b)
    return h.hexdigest()

def verify(root=ROOT,name='SOURCE_MANIFEST.json'):
    entries=json.loads((root/name).read_text())['files']
    for rel,expected in entries.items():
        if not (root/rel).is_file() or sha(root/rel)!=expected:raise RuntimeError('HASH_MISMATCH '+name+' '+rel)
    print(name.replace('.json','')+'_PASS',len(entries),'files',flush=True)
    return len(entries)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--with-outputs',action='store_true');a=p.parse_args()
    verify();
    if a.with_outputs:verify(ROOT,'OUTPUT_MANIFEST.json')
