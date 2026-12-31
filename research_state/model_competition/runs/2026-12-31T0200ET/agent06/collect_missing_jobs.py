import json,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def get(path):
 with urllib.request.urlopen('https://api.github.com/repos/edubcnb-blip/quantnotpruvate'+path,timeout=30) as r:return json.load(r)
rs=json.loads(Path('feedback_fresh_runs.json').read_text());jobs=json.loads(Path('feedback_fresh_jobs.json').read_text());ids={r['run_id'] for r in jobs};tree={r['path']:r for r in json.loads(Path('../coordinator/main_tree.json').read_text())['tree']}
for r in rs:
 path=[p for p in tree if p.startswith('research_state/backend_runs/') and p.endswith(f'/{r["id"]}.{r["run_attempt"]}.json')]
 if len(path)!=1:raise RuntimeError('No unique receipt path')
 r['expected_receipt']=path[0];r['on_pinned_main']=path[0]+'.gz' in tree
def find(r):
 try:
  js=get(f'/actions/runs/{r["id"]}/jobs?per_page=100')['jobs']
  return {'run_id':r['id'],'jobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in js],'error':None}
 except Exception as e:return {'run_id':r['id'],'jobs':[],'error':str(e)}
with ThreadPoolExecutor(max_workers=8) as ex:jobs+=list(ex.map(find,[r for r in rs if r['on_pinned_main'] and r['id'] not in ids]))
Path('feedback_fresh_runs.json').write_text(json.dumps(rs,indent=2)+'\n')
Path('feedback_fresh_jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
print('verified tree receipt paths',len(rs),'job listings',len(jobs),'errors',sum(r['error'] is not None for r in jobs))
