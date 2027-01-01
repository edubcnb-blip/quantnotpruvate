#!/usr/bin/env python3
import pathlib,json,urllib.request,concurrent.futures,time
P=pathlib.Path('inputs')
repo='edubcnb-blip/quantnotpruvate'
runs=[r['id'] for r in json.loads((P/'backend_runs.json').read_text())['workflow_runs'][:3]]+[r['id'] for r in json.loads((P/'v4_runs.json').read_text())['workflow_runs']]
def f(r):
 try:
  u='https://api.github.com/repos/'+repo+'/actions/runs/'+str(r)+'/jobs?per_page=30&check='+str(time.time_ns())
  req=urllib.request.Request(u,headers={'User-Agent':'OmniQuant-competition/1.0','Cache-Control':'no-cache'}); b=urllib.request.urlopen(req,timeout=40).read();(P/f'jobs_{r}.json').write_bytes(b);d=json.loads(b);return r,[{'id':x['id'],'name':x['name'],'status':x['status'],'conclusion':x['conclusion'],'steps':[(s['name'],s['conclusion']) for s in x.get('steps',[])]} for x in d['jobs']]
 except Exception as e:return r,{'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: jobs=dict(e.map(f,runs))
(P/'fresh_jobs_summary.json').write_text(json.dumps(jobs,indent=2)+'\n');print(json.dumps(jobs,indent=2))
