import urllib.request,json,time,hashlib,datetime,concurrent.futures
from pathlib import Path
root=Path('jan01');repo='edubcnb-blip/quantnotpruvate'
def get(u):
 for i in range(3):
  try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'OmniQuant-competition/1.0','Cache-Control':'no-cache'}),timeout=40).read()
  except Exception:
   if i==2:raise
   time.sleep(i+1)
def api(p):return json.loads(get('https://api.github.com/repos/'+repo+p))
def branch(b):
 h=api('/git/ref/heads/'+b+'?check='+str(time.time_ns()))['object']['sha'];c=api('/git/commits/'+h); tr=c['tree']['sha']; t=api('/git/trees/'+tr+'?recursive=1');assert not t.get('truncated')
 (root/'coordinator'/f'{b}_tree.json').write_text(json.dumps(t))
 return b,{'head':h,'tree':tr}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e: branches=dict(e.map(branch,['main','model-competition-reports','operations-reports']))
h=branches['main']['head']; tree={x['path']:x['sha'] for x in json.loads((root/'coordinator/main_tree.json').read_text())['tree'] if x['type']=='blob'}
def raw(p,commit,expected,dest):
 b=get('https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+p)
 sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest();assert sha==expected,(p,sha,expected)
 dest.write_bytes(b)
 return dict(path=p,blob=sha,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
paths=['public/outcome_predictions.json','public/historical_results.json','models.zip','public/expanded_stats.json']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: fs=list(e.map(lambda p:raw(p,h,tree[p],root/'inputs'/p.rsplit('/',1)[-1]),paths))
pins=dict(main=h,main_tree=branches['main']['tree'],files=fs,branches=branches,pinned_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(root/'coordinator/pins.json').write_text(json.dumps(pins,indent=2)+'\n')
op=branches['operations-reports']['head'];ot={x['path']:x['sha'] for x in json.loads((root/'coordinator/operations-reports_tree.json').read_text())['tree'] if x['type']=='blob'};p='research_state/operations/OPERATIONAL_PUNCH_OUT_REGISTER_INTAKE.md'
raw(p,op,ot[p],root/'coordinator/OPERATIONAL_PUNCH_OUT_REGISTER_INTAKE.md')
print(json.dumps(pins,indent=2),flush=True)
