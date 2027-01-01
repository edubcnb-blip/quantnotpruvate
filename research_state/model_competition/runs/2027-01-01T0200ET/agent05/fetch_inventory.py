#!/usr/bin/env python3
import pathlib,json,urllib.request,concurrent.futures,time
repo='edubcnb-blip/quantnotpruvate'
P=pathlib.Path(__file__).resolve().parent/'inputs'
queries={
 'v4_cache':'/actions/caches?key=omniquant-v4-trained-&per_page=100',
 'audit_cache':'/actions/caches?key=omniquant-audit-archive-&per_page=100',
 'v4_runs':'/actions/workflows/v4-research.yml/runs?created=>=2026-12-31&per_page=20',
 'backend_runs':'/actions/workflows/main.yml/runs?created=>=2027-01-01&per_page=20',
 'artifacts':'/actions/artifacts?per_page=30',
 'releases':'/releases?per_page=20',
}
def get(t):
 n,p=t
 for i in range(2):
  try:
   r=urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/'+repo+p.replace('>','%3E')+'&check='+str(time.time_ns()),headers={'User-Agent':'OmniQuant-competition/1.0','Cache-Control':'no-cache'}),timeout=40)
   b=r.read(); d=json.loads(b); (P/(n+'.json')).write_bytes(b); return n,dict(status=r.status,summary=(d.get('total_count') if isinstance(d,dict) else len(d)))
  except Exception as e:
   if i: return n,dict(status='FAILED',error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: status=dict(e.map(get,queries.items()))
print(status,flush=True)
(P/'inventory_fetch_status.json').write_text(json.dumps(status,indent=2)+'\n')
