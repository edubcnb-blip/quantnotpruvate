#!/usr/bin/env python3
"""Classify unusable archive rows by forecast status, not treating non-forecasts as missed locks."""
import sys,json,hashlib,collections
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from supervised_feedback import read_pair
manifest=json.loads(Path(sys.argv[2]).read_bytes()); m=collections.Counter();ids=collections.defaultdict(set);badlabels=collections.defaultdict(set);eligible_set=set()
for entry in manifest:
 available,receipt,snap,path=read_pair(entry,sys.argv[3])
 for r in snap['outcomes']['predictions']:
  if not r.get('cutoff_utc'):
   k=(str(r.get('status')),str(r.get('reason')),str(r.get('sport')));m[k]+=1;ids[k].add((r.get('sport'),str(r.get('event_id'))))
 for r in snap['history']['games']:
  if not r.get('home_id') or not r.get('away_id'):
   badlabels[r['sport']].add(str(r['event_id']))
out={'verified_archives':len(manifest),'manifest_sha256':hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest(),'missing_cutoff_by_status':[{'status':k[0],'reason':k[1],'sport':k[2],'occurrences':m[k],'unique_events':len(ids[k])} for k in sorted(m)],'missing_cutoff_research_forecast_unique':len(set.union(set(),*[v for k,v in ids.items() if k[0]=='RESEARCH_FORECAST'])),'missing_cutoff_any_unique':len(set.union(set(),*ids.values())),'missing_historical_team_ids_unique_by_sport':{k:len(v) for k,v in badlabels.items()},'note':'Unavailable predictions are deliberately ineligible, not scheduled forecasts or missed locks. Historical absent identities remain excluded; no reconstruction.'}
print(json.dumps(out,indent=2))
