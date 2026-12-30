#!/usr/bin/env python3
"""Classify missing cutoff exceptions by archive status, no model/gate changes."""
import argparse,json,collections,hashlib
from pathlib import Path
from supervised_feedback import read_pair,fresh,identity,dt
def main():
 p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('cache');p.add_argument('output');a=p.parse_args()
 m=json.loads(Path(a.manifest).read_bytes())
 counts=collections.Counter(); ids=collections.defaultdict(set)
 for entry in m:
  t,r,s,_=read_pair(entry,a.cache)
  if not fresh(r,'outcomes',t): continue
  for row in s['outcomes']['predictions']:
   try: identity(row);dt(row['cutoff_utc'])
   except KeyError as e:
    if e.args[0]!='cutoff_utc': continue
    key=':'.join(map(str,(row['sport'],row.get('status'),row.get('reason'))));counts[key]+=1;ids[key].add(str(row['event_id']))
 result={'counts':dict(counts),'unique_ids':{k:len(v) for k,v in ids.items()},'scope':'Missing cutoff first exception only; unavailable/no-lock are not eligible forecasts and must not be counted as lock defects.'}
 Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))
if __name__=='__main__':main()
