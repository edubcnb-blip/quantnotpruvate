#!/usr/bin/env python3
"""Read-only incremental confirmation audit; never backdate or repair locks."""
import json,sys,collections,datetime as dt,statistics,hashlib
from pathlib import Path
def load(p):return json.loads(Path(p).read_bytes())
def utc(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00')) if s else None
def key(r):return(r['sport'],str(r['event_id']),r['start_utc'])
old,current=map(load,sys.argv[1:3]);oldkeys={key(r) for r in old['locked_results']};rows=[r for r in current['locked_results'] if key(r) not in oldkeys]
assert len(rows)==len(set(map(key,rows)))
batches=collections.defaultdict(list)
for r in rows:
 cutoff=utc(r['start_utc'])-dt.timedelta(hours=1); confirm=utc(r.get('lock_confirmed_utc')); observation=utc(r.get('observed_utc')); predicted=utc(r.get('prediction_utc'))
 delay=(confirm-cutoff).total_seconds() if confirm else None
 row={'sport':r['sport'],'event_id':r['event_id'],'start_utc':r['start_utc'],'actual_t60_utc':cutoff.isoformat(),'prediction_utc':r.get('prediction_utc'),'observed_utc':r.get('observed_utc'),'confirmation_utc':r.get('lock_confirmed_utc'),'actual_delay_s':delay,'observation_before_cutoff':bool(observation and predicted and predicted<=observation<=cutoff),'observation_t4_window':bool(predicted and observation and utc(r['start_utc'])-dt.timedelta(hours=4)<=predicted<=observation<=cutoff),'publication_verified':r.get('publication_verified'),'result':r['result'],'seal_reason':r.get('seal_reason')}
 batches[r.get('lock_confirmed_utc')].append(row)
allrows=[r for b in batches.values() for r in b];delays=[r['actual_delay_s'] for r in allrows if r['actual_delay_s'] is not None]
out={'old_sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'current_sha256':hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest(),'new_locks':len(rows),'by_sport':dict(collections.Counter(r['sport'] for r in rows)),'labels':dict(collections.Counter(r.get('lock_confirmation_status') for r in rows)),'precutoff_observation_ordered':sum(r['observation_before_cutoff'] for r in allrows),'t4_observation_ordered':sum(r['observation_t4_window'] for r in allrows),'confirmed_after_cutoff':sum(d>0 for d in delays),'confirmed_after_start':sum(d>3600 for d in delays),'publication_verified':sum(r['publication_verified'] is True for r in allrows),'delay_seconds':{'min':min(delays),'median':statistics.median(delays),'max':max(delays)} if delays else None,'confirmation_batches':[{ 'confirmation_utc':k,'count':len(v),'rows':v} for k,v in sorted(batches.items())]}
print(json.dumps(out,indent=2))
