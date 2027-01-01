"""Only new exact paired public receipt paths at immutable main tree, no historical run sweep."""
import json, urllib.request, re, hashlib, datetime, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
API='https://api.github.com/repos/edubcnb-blip/quantnotpruvate'
old_file=Path('../../dec31/agent06/feedback_manifest_2026-12-31.json')
assert hashlib.sha256(old_file.read_bytes()).hexdigest()=='94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0'
old=json.loads(old_file.read_text())
paths={x['verification_log'].split()[-1] for x in old}
assert len(paths)==len(old)
prev={r['path']:r['sha'] for r in json.load(open('../../dec31/coordinator/main_tree.json'))['tree'] if r['type']=='blob'}
tree={r['path']:r['sha'] for r in json.load(open('../coordinator/main_tree.json'))['tree'] if r['type']=='blob'}
for p in paths: assert prev.get(p)==tree.get(p) and prev.get(p+'.gz')==tree.get(p+'.gz'),p
candidates=[p for p in tree if re.fullmatch(r'research_state/backend_runs/\d{4}-\d\d-\d\d/\d+\.\d+\.json',p) and p not in prev and p not in paths and p+'.gz' in tree]
def get(path):
 for i in range(2):
  try:
   with urllib.request.urlopen(urllib.request.Request(API+path,headers={'User-Agent':'OmniQuant-competition-audit/1.0'}),timeout=30) as r:return json.load(r)
  except Exception as e:
   if i==1:raise
   time.sleep(1)
def find(p):
 rid,attempt=map(int,re.search(r'/(\d+)\.(\d+)\.json$',p).groups())
 out={'run_id':rid,'run_attempt':attempt,'expected_receipt':p,'receipt_blob_sha':tree[p],'snapshot_blob_sha':tree[p+'.gz']}
 try:
  run=get(f'/actions/runs/{rid}/attempts/{attempt}');out['run_conclusion']=run['conclusion'];out['run_workflow_id']=run['workflow_id'];out['run_path']=run['path']
  if run['conclusion']!='success':return out|{'jobs':[],'error':'run not successful'}
  if run['path'].split('@')[0]!='.github/workflows/main.yml':return out|{'jobs':[],'error':'unexpected workflow'}
  jobs=get(f'/actions/runs/{rid}/attempts/{attempt}/jobs?per_page=100')['jobs']
  return out|{'jobs':[dict(id=j['id'],name=j['name'],conclusion=j['conclusion']) for j in jobs],'error':None}
 except Exception as e:return out|{'jobs':[],'error':repr(e)}
with ThreadPoolExecutor(max_workers=8) as ex: r=list(ex.map(find,sorted(candidates)))
Path('feedback_fresh_runs.json').write_text(json.dumps(r,indent=2)+'\n')
print('prior 166',len(paths),'candidate pairs',len(candidates),'run successful',sum(x.get('run_conclusion')=='success' for x in r),'jobs success',sum(j['conclusion']=='success' for x in r for j in x['jobs']),'errors',sum(x['error'] is not None for x in r),flush=True)
print(r[:1])
