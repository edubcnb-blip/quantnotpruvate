#!/usr/bin/env python3
"""Read exact remote bytes after publishing a dated immutable research-only report."""
import json,hashlib, pathlib, subprocess,concurrent.futures,datetime,sys
head=sys.argv[1]; local=pathlib.Path(sys.argv[2]); out=pathlib.Path(sys.argv[3]);prefix='research_state/model_competition/runs/2026-12-28T0200ET/'
base='https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/'+head+'/'
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def fetch(path):return subprocess.check_output(['curl','-fsSL','--max-time','25','--retry','2','--retry-delay','1',base+path],stderr=subprocess.STDOUT)
def check(p):
 try:
  b=p.read_bytes(); r=fetch(prefix+p.name)
  return {'file':p.name,'bytes':len(r),'sha256':hashlib.sha256(r).hexdigest(),'git_blob_sha1':git(r),'exact_match':b==r}
 except Exception as e:return {'file':p.name,'exact_match':False,'error':str(e)}
files=sorted(local.iterdir());assert len(files)==72
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: rows=list(e.map(check,files))
m=json.loads(fetch(prefix+'manifest_v1.0.json')); assert len(m['published_files'])==71
previous=fetch('research_state/model_competition/runs/2026-12-27T0200ET/cumulative_scorecard_v1.0.json')
protocol=fetch('research_state/model_competition/protocol_v1.0.md')
current=fetch(prefix+'cumulative_scorecard_v1.0.json'); old=json.loads(previous); new=json.loads(current)
def run_bytes(b): 
 s=b.decode();a=s.index('"runs": [')+len('"runs": [');d=json.JSONDecoder();v=[]
 while True:
  while s[a] in ' \t\r\n,':a+=1
  if s[a]==']':return v
  _,z=d.raw_decode(s,a);v.append(s[a:z].encode());a=z
old_runs=run_bytes(previous);new_runs=run_bytes(current)
last=new['runs'][-1];comp=last['competition']
check_history={'prior_scorecard_git_blob':git(previous),'protocol_git_blob':git(protocol),'prior_runs':len(old_runs),'new_runs':len(new_runs),'all_old_run_objects_byte_identical':old_runs==new_runs[:-1],'weights_unchanged':new['weights']==old['weights'],'new_strict_paired_games':comp['strict_paired_games'],'new_qualifying_blocks':comp['qualified_blocks'],'all_paired_scores_null':all(v is None for who in ('champion','challenger') for v in comp[who].values())}
result={'commit':head,'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files_checked':len(rows),'files_exact_match':sum(r['exact_match'] for r in rows),'readbacks':rows,'history_checks':check_history}
out.write_text(json.dumps(result,indent=2)+'\n')
assert result['files_exact_match']==72, [r for r in rows if not r['exact_match']]
assert check_history['prior_scorecard_git_blob']=='f9f449fe4b4c0347c4a34e43745d9b9b55144db3' and check_history['protocol_git_blob']=='064417a531ca8278b98e297b197063fc099723d6' and check_history['all_old_run_objects_byte_identical'] and check_history['weights_unchanged'] and check_history['new_strict_paired_games']==0 and check_history['new_qualifying_blocks']==0 and check_history['all_paired_scores_null']
print(json.dumps({k:v for k,v in result.items() if k!='readbacks'},indent=2))
