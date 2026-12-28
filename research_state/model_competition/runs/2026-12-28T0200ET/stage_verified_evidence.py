#!/usr/bin/env python3
"""Verify this run manifest before staging its public evidence into dec28/<role>."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('report_directory',type=Path);p.add_argument('new_workspace',type=Path);a=p.parse_args()
m=json.loads((a.report_directory/'manifest_v1.0.json').read_bytes())
assert m['run_id']=='2026-12-28T0200ET' and m['source_main']=='27fcd014fed067188635e8a7f5f2aa0bf30d09c6'
roles={'agent05','agent06','agent07','coordinator'}
staged=[]
for n,x in m['published_files'].items():
 assert Path(n).name==n and x['role'] in roles
 b=(a.report_directory/n).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['git_blob_sha1'],n
 dest=a.new_workspace/'dec28'/x['role']/n
 assert not dest.exists() or dest.read_bytes()==b,f'not overwriting {dest}'
 staged.append((dest,b))
for dest,b in staged:
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(b)
print(f'{len(staged)} verified and staged files; no network, model changes or production writes')
