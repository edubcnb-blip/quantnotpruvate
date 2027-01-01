#!/usr/bin/env python3
"""Fetch/verify immutable receipt and snapshot pairs using pinned feedback contract."""
import json,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from supervised_feedback import read_pair
def run(pair):
    try:
        p,r,s,path=read_pair(pair,sys.argv[2])
        return {"job_id":pair["job_id"],"receipt":path,"published":p.isoformat(),"receipt_blob_sha":pair["receipt_blob_sha"],"snapshot_blob_sha":pair["snapshot_blob_sha"],"snapshot_sha256":r["snapshot_sha256"],"ok":True}
    except Exception as e: return {"job_id":pair.get("job_id"),"verification_log":pair.get("verification_log"),"ok":False,"error":repr(e)}
if __name__=="__main__":
    rows=json.loads(Path(sys.argv[1]).read_bytes())
    with ThreadPoolExecutor(max_workers=8) as e:
        result=list(e.map(run,rows))
    Path(sys.argv[3]).write_text(json.dumps(result,indent=2)+"\n")
    print(f"archive pairs {sum(x['ok'] for x in result)}/{len(rows)} verified")
    sys.exit(0 if all(x["ok"] for x in result) else 1)
