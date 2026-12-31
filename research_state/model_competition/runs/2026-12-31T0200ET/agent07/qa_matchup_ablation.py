#!/usr/bin/env python3
"""Separate NBA/NHL paired, retrospective ablation. Never qualifies for original competition."""
import json,sys,math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
j=json.loads(Path(sys.argv[1]).read_bytes())
def calc(r,name):
 p=float(r['p'][name]);y=int(r['y']);c=.5 if p==.5 else int((p>.5)==bool(y));t=min(1-1e-7,max(1e-7,p))
 return np.array([c,(p-y)**2,-y*math.log(t)-(1-y)*math.log(1-t)])
def block_delta(rows,name):
 d=defaultdict(list)
 for r in rows:d[datetime.fromisoformat(r['start_utc']).date()].append(calc(r,name)-calc(r,'champion'))
 blocks=np.array([[len(d[x]),*np.sum(d[x],axis=0)] for x in sorted(d)])
 result={'n':len(rows),'utc_days':len(d),'changed_calls':sum((r['p'][name]>.5)!=(r['p']['champion']>.5) or (r['p'][name]==.5)!=(r['p']['champion']==.5) for r in rows),'delta':dict(zip(['accuracy','brier','log_loss'],np.sum(blocks,axis=0)[1:]/len(rows)))}
 if len(d)>=2:
  v=blocks[np.random.default_rng(20261224).integers(0,len(d),(10000,len(d)))].sum(1)
  result['day_block_ci95']={k:list(map(float,np.percentile(v[:,i+1]/v[:,0],[2.5,97.5]))) for i,k in enumerate(('accuracy','brier','log_loss'))}
 else:result['day_block_ci95']=None
 return result
out={}
for s in ('NBA','NHL'):
 rows=[r for r in j['rows'] if r['sport']==s]
 out[s]={'paired_stats':{name:block_delta(rows,name) for name in ('form20','h2h10','both')},'available':{'form':sum(r['form_available'] for r in rows),'h2h':sum(r['h2h_available'] for r in rows)},'sample_below_protocol':True}
print(json.dumps({'sports':out,'scope':'RETROSPECTIVE_NO_FIT_FINAL_START_PROXY','strict_score':None,'promotion_eligible':False},indent=2))
