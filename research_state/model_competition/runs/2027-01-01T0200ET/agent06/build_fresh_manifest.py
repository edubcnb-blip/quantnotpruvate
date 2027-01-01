"""Append receipt candidates only when the exact successful backend job proves publication; pin blob values and then read_pair verifies actual commit bytes."""
import json,hashlib,re
from pathlib import Path
from supervised_feedback import MARKER,dt
old_file=Path('../../dec31/agent06/feedback_manifest_2026-12-31.json')
assert hashlib.sha256(old_file.read_bytes()).hexdigest()=='94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0'
old=json.loads(old_file.read_text());paths={x['verification_log'].split()[-1] for x in old}
tree={r['path']:r['sha'] for r in json.load(open('../coordinator/main_tree.json'))['tree'] if r['type']=='blob'}
pinned=dt(json.load(open('../coordinator/pins.json'))['pinned_utc'])
runs={r['run_id']:r for r in json.load(open('feedback_fresh_runs.json'))}
entries=[];blocked=[];checks=[]
for job in json.load(open('feedback_fresh_log_proofs.json')):
 try:
  assert job['conclusion']=='success' and len(job['lines'])==1 and not job['error']
  r=runs[job['run_id']];assert r['run_conclusion']=='success' and not r['error']
  assert any(j['id']==job['job_id'] and j['conclusion']=='success' for j in r['jobs'])
  line=job['lines'][0];match=MARKER.fullmatch(line);assert match
  timestamp,commit,path=match.groups();assert dt(timestamp)<=pinned and path==r['expected_receipt'] and path not in paths
  receipt_blob=tree[path];snapshot_blob=tree[path+'.gz'];assert receipt_blob==r['receipt_blob_sha'] and snapshot_blob==r['snapshot_blob_sha']
  entries.append(dict(job_id=job['job_id'],verification_log=line,receipt_blob_sha=receipt_blob,snapshot_blob_sha=snapshot_blob))
  checks.append(dict(job_id=job['job_id'],run_id=job['run_id'],commit_from_log=commit,path=path,receipt_blob_sha=receipt_blob,snapshot_blob_sha=snapshot_blob,pinned_main_tree_sha=json.load(open('../coordinator/pins.json'))['main_tree']))
  paths.add(path)
 except Exception as e:blocked.append({'job':job,'error':repr(e)})
entries.sort(key=lambda e:dt(e['verification_log'].split()[0]))
Path('feedback_fresh_tree_evidence.json').write_text(json.dumps(dict(fresh=checks,accepted=len(entries),blocked=blocked),indent=2)+'\n')
Path('feedback_manifest_2027-01-01.json').write_text(json.dumps(old+entries,indent=2)+'\n')
print('prior manifest unchanged',len(old),'new proof',len(entries),'total',len(paths),'blocked',len(blocked))
