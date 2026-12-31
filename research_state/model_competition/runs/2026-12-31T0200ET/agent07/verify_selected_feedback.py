#!/usr/bin/env python3
"""Read-only independent remote raw-byte and Git-tree verification for sampled new publication receipts."""
from pathlib import Path
import hashlib,json,gzip,subprocess,sys
from datetime import datetime
p=Path(__file__).resolve().parent
repo='edubcnb-blip/quantnotpruvate'
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def get(url):return subprocess.check_output(['curl','-fSsL','--max-time','30',url])
results=[]
for x in json.loads((p/'qa_feedback_selected_logs.json').read_bytes()):
 ts,marker,commit,path=x['verification_log'].split()
 assert x['exact_publication_log_readback']
 c=json.loads(get(f'https://api.github.com/repos/{repo}/git/commits/{commit}')); assert c["sha"]==commit
 tr=json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{c["tree"]["sha"]}?recursive=1')); assert not tr['truncated']
 paths={x['path']:x['sha'] for x in tr['tree']}
 r=get(f'https://raw.githubusercontent.com/{repo}/{commit}/{path}');snap=get(f'https://raw.githubusercontent.com/{repo}/{commit}/{path}.gz')
 assert blob(r)==paths[path]==x['receipt_blob_sha']
 assert blob(snap)==paths[path+'.gz']==x['snapshot_blob_sha']
 j=json.loads(r);json.loads(gzip.decompress(snap))
 assert hashlib.sha256(snap).hexdigest()==j['snapshot_sha256'] and j['snapshot_path']==path+'.gz'
 assert datetime.fromisoformat(j['captured_utc'])<=datetime.fromisoformat(ts)
 results.append({**x,'commit_tree':c['tree']['sha'],'receipt_sha256':hashlib.sha256(r).hexdigest(),'snapshot_sha256':hashlib.sha256(snap).hexdigest(),'verified_remote_tree_and_raw_bytes':True})
print(json.dumps(results,indent=2))
