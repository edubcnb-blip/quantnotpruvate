import json,hashlib,urllib.request,time,gzip,concurrent.futures
from pathlib import Path
r=Path('jan01/coordinator');pins=json.loads((r/'pins.json').read_text());h=pins['main'];repo='edubcnb-blip/quantnotpruvate'
tree={x['path']:x['sha'] for x in json.loads((r/'main_tree.json').read_text())['tree'] if x['type']=='blob'}
def get(u):
 for i in range(3):
  try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'OmniQuant-competition/1.0'}),timeout=40).read()
  except Exception:
   if i==2:raise
   time.sleep(i+1)
def raw(p):
 b=get('https://raw.githubusercontent.com/'+repo+'/'+h+'/'+p);s=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest();assert s==tree[p]
 (r/p.rsplit('/',1)[-1]).write_bytes(b)
 return p,{'blob':s,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
receipt='research_state/backend_runs/2027-01-01/53100944503.1.json'
paths=['adaptive_v4.py','run_backend.py','.github/workflows/v4-research.yml','ADAPTIVE_V4.md',receipt,receipt+'.gz']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: files=dict(e.map(raw,paths))
rc=json.loads((r/receipt.rsplit('/',1)[-1]).read_bytes());gz=(r/(receipt+'.gz').rsplit('/',1)[-1]).read_bytes();assert hashlib.sha256(gz).hexdigest()==rc['snapshot_sha256']; snap=json.loads(gzip.decompress(gz))
for key in ('outcomes','history','expanded'):
 p=rc['sources'][key]['source'];b=(r.parent/'inputs'/p).read_bytes();assert hashlib.sha256(b).hexdigest()==rc['sources'][key]['source_sha256']
res={'source_main':h,'files':files,'receipt':rc,'snapshot_sha_matches':True}
(r/'current_receipt_evidence.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({'coverage':rc['coverage'],'captured_utc':rc['captured_utc'],'status':rc['status'],'sources':{k:v['source_timestamp'] for k,v in rc['sources'].items()},'files':files},indent=2))
