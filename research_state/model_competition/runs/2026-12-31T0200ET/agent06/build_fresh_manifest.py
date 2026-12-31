import json,hashlib,re
from pathlib import Path
from datetime import datetime
from supervised_feedback import MARKER, dt
old=json.loads(Path('../../dec30/agent06/feedback_manifest_2026-12-30.json').read_text())
assert hashlib.sha256(Path('../../dec30/agent06/feedback_manifest_2026-12-30.json').read_bytes()).hexdigest()=='477b89c31f61fd2ff0ffb6b7fb97a15432a9bdf9db97cce1e8daa5e0ea9bb6f3'
tree={r['path']:r for r in json.loads(Path('../coordinator/main_tree.json').read_text())['tree']}
pinned=dt(json.loads(Path('../coordinator/pins.json').read_text())['pinned_utc'])
proven={r['id']:r for r in json.loads(Path('feedback_fresh_runs.json').read_text())}
paths={x['verification_log'].split()[-1] for x in old}
entries=[]; blocked=[]; checks=[]
for job in json.loads(Path('feedback_fresh_log_proofs.json').read_text()):
 try:
  assert job['conclusion']=='success' and len(job['lines'])==1 and not job['error']
  line=job['lines'][0];match=MARKER.fullmatch(line);assert match
  timestamp,commit,path=match.groups(); assert dt(timestamp)<=pinned and path==proven[job['run_id']]['expected_receipt']
  assert path not in paths
  receipt_blob=tree[path]['sha'];snapshot_blob=tree[path+'.gz']['sha']
  entries.append({'job_id':job['job_id'],'verification_log':line,'receipt_blob_sha':receipt_blob,'snapshot_blob_sha':snapshot_blob})
  checks.append({'job_id':job['job_id'],'run_id':job['run_id'],'commit_from_log':commit,'path':path,'receipt_blob_sha':receipt_blob,'snapshot_blob_sha':snapshot_blob,'pinned_main_tree_sha':json.loads(Path('../coordinator/pins.json').read_text())['main_tree']})
  paths.add(path)
 except Exception as exc:blocked.append({'job':job,'error':repr(exc)})
entries.sort(key=lambda e:dt(e['verification_log'].split()[0]))
Path('feedback_fresh_tree_evidence.json').write_text(json.dumps({'fresh':checks,'accepted':len(entries),'blocked':blocked},indent=2)+'\n')
m=old+entries
Path('feedback_manifest_2026-12-31.json').write_text(json.dumps(m,indent=2)+'\n')
print('prior manifest unchanged',len(old),'new proof count',len(entries),'unique total',len(paths),'blockers',len(blocked))
