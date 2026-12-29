#!/usr/bin/env python3
"""Compare separate immutable legacy grade reports, no pooling or new settlement."""
import sys,json,collections,hashlib
from pathlib import Path
p,c=[json.loads(Path(p).read_bytes()) for p in sys.argv[1:3]]
def key(r):return r['sport'],r['event_id'],r['start_utc']
a={key(r):r for r in p['grades']};b={key(r):r for r in c['grades']}
assert len(a)==len(p['grades']) and len(b)==len(c['grades'])
changed=collections.Counter(f for k,r in a.items() if k in b for f in set(r)|set(b[k]) if r.get(f)!=b[k].get(f));added=b.keys()-a.keys()
out={'prior_sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'current_sha256':hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest(),'prior_graded':len(a),'current_graded':len(b),'new_unique_grades':len(added),'removed_grades':len(a.keys()-b.keys()),'overlap_differing_fields':dict(changed),'added_by_sport':dict(collections.Counter(k[0] for k in added)),'scope':'Only legacy v2 capture; no pooling with v1; repeated final export timestamp is not changed grade.'}
print(json.dumps(out,indent=2,sort_keys=True))
