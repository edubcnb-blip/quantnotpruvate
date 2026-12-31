#!/usr/bin/env python3
"""Hash-pinned comparative diagnostic of append-only receipt rows and newly settled Champion misses.
No fitting, wagering, private data, or production writes. Independent sport reports and exact identity only.
Usage: python receipt_incremental_diagnostic.py <prior-receipt> <new-receipt> <prior-replay> <new-replay> <outcomes> <feedback> <output>
"""
import hashlib, json, sys
from collections import Counter
from pathlib import Path
from matchup_receipt_diagnostic import ownmetrics, SPORTS
from supervised_feedback import metrics

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p, expected):
    if sha(p)!=expected: raise ValueError(f"Hash mismatch {p}")
    return json.loads(Path(p).read_bytes())

def receipt_key(r):
    return tuple(r[k] for k in ('sport','event_id','home_id','away_id','start','model_sha256'))
def lock_key(r):
    return (r['sport'],str(r['event_id']),r['start_utc'])
def index(rows,key):
    ans={key(r):r for r in rows}
    if len(ans)!=len(rows): raise ValueError("Duplicate identities")
    return ans

def diff(a,b):
    return sorted(set(b)-set(a)),sorted(set(a)-set(b)),sorted(k for k in set(a)&set(b) if a[k]!=b[k])

def diagnostic(old,current,old_replay,current_replay,outcomes,feedback):
    a,b=(index(x['records'],receipt_key) for x in (old,current))
    added,removed,revised=diff(a,b)
    new=[b[k] for k in added]; model_gates={(r['sport'],r['model_sha256']):r for r in feedback['models']}
    models={}
    for s in SPORTS:
        r=[r for r in new if r['sport']==s]
        features=sorted(set(k for row in r for k in row['features']))
        gates=[z for (sport,_),z in model_gates.items() if sport==s]
        assert len(gates)==1, "New model SHA or unavailable sport; do not pool"
        g=gates[0]
        c=g['training_classes']; mins=feedback['thresholds']
        models[s]={'added':len(r),'baseline':metrics(r,'p'),'new_feature_direction':{k:ownmetrics(r,k) for k in features},'verified_training_after_embargo':g['training_count'],
                   'additional_verified_labels_to_count_gate':max(0,mins['min_train']-g['training_count']),
                   'additional_away_labels_to_class_gate':max(0,mins['min_class']-c.get('0',0)),
                   'additional_home_labels_to_class_gate':max(0,mins['min_class']-c.get('1',0)),
                   'fit_status':g['fit_status'],'paired_raw':g['paired_raw'],'paired_calibrated':g['paired_calibrated']}
    oldlocks,newlocks=(index(x['cohorts']['locked']['records'],lock_key) for x in (old_replay,current_replay))
    oldnew,_,_=diff(oldlocks,newlocks)
    raw=index(outcomes['locked_results'],lock_key)
    missed=[]
    for k in oldnew:
        m=newlocks[k]
        if m['sport'] not in ('NBA','NHL') or m['p']==.5 or (m['p']>.5)==bool(m['y']):continue
        g=raw[k]; key=(g['sport'],str(g['event_id']),str(g['home_id']),str(g['away_id']),g['start_utc'],g['model_sha256'])
        matched=b.get(key)
        missed.append({
          **{i:g.get(i) for i in ['sport','event_id','start_utc','home','away','predicted_winner','actual_winner','raw_home_probability','raw_away_probability','home_win_pct','away_win_pct','home_avg_margin','away_avg_margin','home_sample','away_sample','prediction_utc','observed_utc','cutoff_utc','lock_confirmed_utc','publication_verified','final_home_score','final_away_score']},
          'separate_receipt_matched':matched is not None,
          'receipt_path':matched.get('forecast_receipt') if matched else None,
          'receipt_publication':matched.get('published') if matched else None,
          "receipt_features":matched.get('features') if matched else None,
          "directions_consistent_with_actual_result": [n for n,v in matched['features'].items() if v is not None and abs(v)>1e-12 and (v>0)==bool(m['y'])] if matched else None,
          "warning":"Retrospective examination of exact published pregame features, not a proof of causal factor or a model improvement."
        })
    return {'previous_records':len(a),'current_records':len(b),'unchanged_prior':len(set(a)&set(b))-len(revised),'new_records':len(added),'removed_records':len(removed),'revised_prior':len(revised),
     'removed_identities':removed,'revised_identities':revised,'sport_reports':models,'newly_graded_nba_nhl_misses':missed,'limitation':'Immutable first eligible receipt rows; date-ordered historical label embargo and separate league model only. Directional comparisons are not calibrated probabilities or a new fit; no ROI/drawdown without verified prices.'}

def main():
    *paths,output=sys.argv[1:]
    data=[read(p,s) for p,s in zip(paths,PINS,strict=True)]
    d=diagnostic(*data); d['input_sha256']=PINS
    Path(output).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')

PINS=['bee790fb0a856f408df8315aad8cc22fc58fb70926b5a7a317c3be54ef7272a9', 'db4479ce11ea859e0365d493a964d6ba147e16a9d00084be12341f2231a82658', '289b44ab0c6ecfa3777d64f226714f208675eb521d8897f864df6653055f91d7', '0832e0cc1d6eede5616fcf467aeb85c1b50babc1da98745e21afd387fd1c59b5', '7f4e2ed0684fffc3e0de0aee672711bd762c83a64d12dbffe6c747ad5fcbc842', 'd805c9bac0c541bc3ce3ec7aa4030f641103eb46f7473075825f292bbe0b0b13']
if __name__=='__main__':main()
