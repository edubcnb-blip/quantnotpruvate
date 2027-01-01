import json,hashlib,pathlib,urllib.request,shutil,concurrent.futures
p=pathlib.Path('.'); prev=p/'../../dec31/agent05'
pins=json.loads((p/'../coordinator/pins.json').read_bytes())
tree={v['path']:v for v in json.loads((p/'../coordinator/main_tree.json').read_bytes())['tree']}
original=json.loads((prev/'challenger_report_v1.0.json').read_bytes())
def proof(path,b):
 blob=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
 sha=hashlib.sha256(b).hexdigest()
 assert blob==tree[path]['sha'],path
 return dict(path=path,blob=blob,sha256=sha,bytes=len(b))
for r in pins['files']:
 v=proof(r['path'],(p/'../inputs'/pathlib.Path(r['path']).name).read_bytes());assert v==r,r
sources=[
 ('adaptive_v4.py',prev/'inputs/adaptive_v4.py'),
 ('audit_advanced.py',prev/'inputs/audit_advanced.py'),
 ('.github/workflows/v4-research.yml',prev/'inputs/v4-research.yml'),
 ('.github/workflows/main.yml',prev/'inputs/main.yml'),
 ('run_backend.py',p/'../../dec31/coordinator/run_backend.py'),
 ('research_state/backend_runs/2027-01-01/53100944503.1.json',None),
 ('research_state/backend_runs/2027-01-01/53100944503.1.json.gz',None)]
def fetch(spec):
 path,local=spec; b=local.read_bytes() if local and local.exists() else b''
 if b and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==tree[path]['sha']: status='VERIFIED_UNCHANGED'
 else:
  req=urllib.request.Request('https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/'+pins['main']+'/'+path,headers={'User-Agent':'OmniQuant-competition/1.0','Cache-Control':'no-cache'})
  b=urllib.request.urlopen(req,timeout=45).read();status='VERIFIED_EXACT_PIN_READ'
 v=proof(path,b);v['status']=status
 dest=p/'inputs'/pathlib.Path(path).name;dest.write_bytes(b)
 old=next((x for x in original['actions_inventory']['source_proof'] if x['path']==path),None)
 if old and status=='VERIFIED_UNCHANGED': assert old['sha256']==v['sha256']
 return v
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: allproof=list(e.map(fetch,sources))
receipt=json.loads((p/'inputs/53100944503.1.json').read_bytes())
assert receipt['snapshot_sha256']==allproof[-1]['sha256']
for k,i in [('outcomes',0),('history',1),('expanded',3)]:assert receipt['sources'][k]['source_sha256']==pins['files'][i]['sha256']
print(json.dumps(allproof,indent=2))
json.dump(allproof,(p/'source_proof.json').open('w'),indent=2)
