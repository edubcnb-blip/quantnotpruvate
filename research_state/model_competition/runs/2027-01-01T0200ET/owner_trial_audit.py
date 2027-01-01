#!/usr/bin/env python3
"""Read-only ID and coverage audit against one exact public main pin."""
import collections,hashlib,json
from pathlib import Path
r=Path(__file__).resolve().parent
data=Path(r.parent/'inputs/outcome_predictions.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
d=json.loads(data.read_bytes())
pins=json.loads((r/'pins.json').read_bytes())
tree={x['path']:x['sha'] for x in json.loads((r/'main_tree.json').read_bytes())['tree'] if x['type']=='blob'}
sources={}
for path in ('adaptive_v4.py','run_backend.py','.github/workflows/v4-research.yml','ADAPTIVE_V4.md'):
 b=(r/path.rsplit('/',1)[-1]).read_bytes();assert blob(b)==tree[path]
 sources[path]={'git_blob':blob(b),'sha256':sha(b)}
sports={}
for s in ('NBA','NHL','NFL','NCAAF','NCAAB'):
 rows=[x for x in d['predictions'] if x['sport']==s]
 f=[x for x in rows if x.get('status')=='RESEARCH_FORECAST']
 sports[s]={'upcoming':len(rows),'forecasts':len(f),'unavailable':len(rows)-len(f),'model_ids':dict(collections.Counter(x.get('model_version') for x in f)),'v4_selected':sum(x.get('model')=='V4_ADAPTIVE' for x in f),'missing_reasons':dict(collections.Counter(str(x.get('reason')) for x in rows if x.get('status')!='RESEARCH_FORECAST'))}
result={'main':pins['main'],'export_sha256':sha(data.read_bytes()),'sources':sources,'sports':sports,'approval_path_tracked_in_main':'v4_promotion.json' in tree,
 'owner_trial_active_in_export':any(r['v4_selected'] for r in sports.values()),
 'note':'Source read: run_backend invokes production_transform only if v4_promotion.json is a file. select_production requires reviewed approval and passed cohorts; capture requires fresh <=48h package and matched pregame context. This proves tracked source and exported selections only, not filesystem contents of runner. The owner trial is not active in this pinned export; no production changes.'}
assert blob(data.read_bytes())==tree['public/outcome_predictions.json']
print(json.dumps(result,indent=2))
