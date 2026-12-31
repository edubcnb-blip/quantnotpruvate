import json,urllib.request,re
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
API='https://api.github.com/repos/edubcnb-blip/quantnotpruvate'
def get(path):
 with urllib.request.urlopen(API+path,timeout=30) as r:return json.load(r)
old=json.loads(Path('../../dec30/agent06/feedback_manifest_2026-12-30.json').read_text())
last=max(x['verification_log'].split()[0] for x in old)
paths={x['verification_log'].split()[-1] for x in old}
tree={r['path']:r for r in json.loads(Path('../coordinator/main_tree.json').read_text())['tree']}
runs=get('/actions/workflows/main.yml/runs?per_page=100')['workflow_runs']
new=[]
for r in runs:
 if r['created_at']<=last or r['conclusion']!='success':continue
 receipt=f"research_state/backend_runs/{r['created_at'][:10]}/{r['id']}.{r['run_attempt']}.json"
 if receipt in paths:continue
 new.append({k:r.get(k) for k in ['id','created_at','updated_at','conclusion','head_sha','run_attempt']}|{'expected_receipt':receipt,'on_pinned_main':receipt in tree and receipt+'.gz' in tree})
Path('feedback_fresh_runs.json').write_text(json.dumps(new,indent=2)+'\n')
def find(r):
 try:
  js=get(f'/actions/runs/{r["id"]}/jobs?per_page=100')['jobs']
  return {'run_id':r['id'],'jobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in js],'error':None}
 except Exception as e:return {'run_id':r['id'],'jobs':[],'error':str(e)}
with ThreadPoolExecutor(max_workers=8) as ex:jobs=list(ex.map(find,[r for r in new if r['on_pinned_main']]))
Path('feedback_fresh_jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
print('fresh',len(new),'pin receipts',sum(r['on_pinned_main'] for r in new),'job listings',len(jobs),'jobs',sum(len(r['jobs']) for r in jobs),'error',sum(r['error'] is not None for r in jobs))
print(jobs[:2])
