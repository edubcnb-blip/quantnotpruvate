#!/usr/bin/env python3
"""Replay frozen Champion directly from exact first-published receipt rows (no fitting).
Inputs are hash-pinned public research artifacts. No claims of official competition, ROI or provenance inside external provider.
"""
import hashlib,sys,json,math,io,zipfile,warnings
from datetime import timedelta
from pathlib import Path
from collections import Counter,defaultdict
from supervised_feedback import read_pair,assemble,fresh,identity,dt,probability,metrics
from champion_replay import PRIMARY,FEATURES,MODEL_SHA
from matchup_receipt_diagnostic import match_expanded
import pandas as pd
import joblib
MANIFEST_SHA='94a7f7b3560de3cc4afb3278e2d00e2315e8e60f55a4b74bca32c32c47a7e2c0'
SOURCE_SHA='dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1'
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def uniq(rows,key):
    good=[]
    for r in rows:
        try:
            if identity(r)==key:good.append(r)
        except (KeyError,ValueError,TypeError):pass
    if len(good)!=1:raise ValueError(f"Expected unique keyed row, found {len(good)} ({key})")
    return good[0]
def replay(manifest,cache,model_path,asof):
    if (digest(manifest)!=MANIFEST_SHA or digest(model_path)!=MODEL_SHA or digest(Path(__file__).with_name('supervised_feedback.py'))!=SOURCE_SHA):
        raise ValueError("Hash mismatch, no replay")
    pairs=[read_pair(x,cache) for x in json.load(open(manifest))]
    pairs=[p for p in pairs if p[0]<=asof]
    refs={p[3]:p for p in pairs}
    if len(refs)!=len(pairs):raise ValueError('Duplicate receipt paths')
    records, counts=assemble(pairs)
    groups=defaultdict(list);miss=Counter(); errors=[]; verified=[]
    for r in records:
        sport=r['sport']; key=(sport,r['event_id'],r['home_id'],r['away_id'],r['start'])
        try:
            published,receipt,snap,path=refs[r['prediction_receipt']]
            label_pub,label_receipt,label_snap,label_path=refs[r['final_receipt']]
            assert published==r['prediction_available'] and dt(snap['outcomes']['generated_utc'])<=published
            assert label_pub==r['label_available']<=asof and label_pub>key[-1] and published<label_pub
            assert fresh(receipt,'outcomes',published) and fresh(label_receipt,'history',label_pub)
            assert snap['outcomes']['model_sha256']==MODEL_SHA and snap['outcomes']['model_version']=='v1.6_raw'
            pred=uniq(snap['outcomes']['predictions'],key);final=uniq(label_snap['history']['games'],key)
            assert pred['model_sha256']==MODEL_SHA and pred['model']==PRIMARY[sport]
            assert pred['model_version']=='v1.6_raw' and pred['status']=='RESEARCH_FORECAST' and pred['mode']=='TRACK_ONLY'
            observed,predicted,cut=map(dt,[pred['observed_utc'],pred['prediction_utc'],pred['cutoff_utc']])
            assert key[-1]-timedelta(hours=4)<=predicted<=observed<=published<=cut<=key[-1]-timedelta(hours=1)
            source_latest=dt(snap['outcomes']['model_source_latest_utc']);assert predicted>source_latest+timedelta(hours=24)
            assert final['state']=='post' and final['source']=='ESPN final scoreboard'
            assert final['home_score']!=final['away_score'] and int(final['home_score']>final['away_score'])==r['y']
            assert abs(probability(pred)-r['p'])<=1e-10
            raw=[pred[x] for x in ['home_win_pct','away_win_pct','home_avg_margin','away_avg_margin','home_sample','away_sample']]
            assert all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in raw) and min(raw[-2:])>=3
            h,a,hm,am,hn,an=raw; features=[h,a,hm,am,h-a,hm-am,hn,an]
            # Independently count duplicate exact expanded rows; inventory published expanded fields only.
            exp=match_expanded(snap['expanded']['games'],key,published,receipt) if fresh(receipt,'expanded',published) else None
            if exp is None:miss['expanded_missing']+=1
            else:
                n=0
                for x in snap['expanded']['games']:
                    try:
                        if identity(dict(x,start_utc=x['date']))==key:n+=1
                    except (KeyError,ValueError,TypeError):pass
                assert n==1
            groups[sport].append((r,features,published,source_latest,path,label_path,exp is not None))
        except (KeyError,ValueError,TypeError,AssertionError) as e:
            errors.append({'sport':sport,'event_id':r['event_id'],'error':repr(e)})
    z=zipfile.ZipFile(model_path)
    summary={}
    for sport,group in sorted(groups.items()):
        name=[x for x in z.namelist() if Path(x).name==f'{sport}_{PRIMARY[sport]}.joblib']; assert len(name)==1
        b=z.read(name[0])
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            model=joblib.load(io.BytesIO(b))
        assert list(model['features'])==FEATURES and set(model['model'].classes_)=={0,1}
        fitted=model['model'].predict_proba(pd.DataFrame([r[1] for r in group],columns=FEATURES))[:,list(model['model'].classes_).index(1)]
        err=[abs(float(v)-row[0]['p']) for v,row in zip(fitted,group)]
        summary[sport]={'n':len(err),'component_sha256':hashlib.sha256(b).hexdigest(),'matched_at_1e_10':sum(v<=1e-10 for v in err),'max_abs_error':max(err),'baseline':metrics([row[0] for row in group],'p'),'expanded_unique':sum(row[-1] for row in group),'first_forecast_publication':min(row[2].isoformat() for row in group),'last_forecast_publication':max(row[2].isoformat() for row in group),'declared_source_cutoffs':sorted({row[3].isoformat() for row in group})}
    return {'status':'DIAGNOSTIC_ONLY','model_archive_sha256':MODEL_SHA,'manifest_sha256':MANIFEST_SHA,'as_of':asof.isoformat(),'archive_assembly':counts,'actual_verified_first_published_replay':sum(v['n'] for v in summary.values()),'matching_at_tolerance':sum(v['matched_at_1e_10'] for v in summary.values()),'excluded_or_error':errors,'feature_missing':dict(miss),'sport_reports':summary,'strict_original_competition_count':0,'loophole_protection':'No use of expanding stats or later outcomes at prediction time; only exact published Champion model inputs. Source feature provider and original model training lineage remain uncertified; odds unavailable, no new fit, no pairing with original Challenger.'}
if __name__=='__main__':
    manifest,cache,model,asof,out=sys.argv[1:]
    d=replay(manifest,cache,model,dt(asof))
    Path(out).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
    print(json.dumps(d,indent=2))
