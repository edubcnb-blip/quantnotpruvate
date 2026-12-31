#!/usr/bin/env python3
"""No-fit feature coverage & directional diagnostics using ONLY verified pregame receipt pairs.
No shared model or weight, no market inputs, no production writes. A directional signal is not a calibrated probability.
"""
import json,sys,math,collections
from pathlib import Path
from supervised_feedback import read_pair,assemble,fresh,dt,identity,metrics
from datetime import timedelta
SPORTS=['NBA','NHL','NFL','NCAAF','NCAAB']
SPECIFIC={
'NBA':['pace','opponent-adjusted efficiency','effective field goal rate','turnover rate','offensive rebounding rate','free-throw rate','lineup/minutes/injury availability','travel/back-to-back detail'],
'NHL':['five-on-five xG','shot quality/volume','starting goalie','GSAx/save quality','PP/PK','travel'],
'NFL':['EPA/play','success rate','QB efficiency/availability','pressure/sacks','turnovers','explosive plays','special teams','weather'],
'NCAAF':['opponent-adjusted efficiency/EPA','success/explosiveness','schedule/conference strength','QB/roster availability','bowl opt-outs/transfers','coaching context'],
'NCAAB':['opponent-adjusted efficiency','effective field goal rate','turnover rate','offensive rebounding rate','free throw rate','tempo','opponent tier','roster availability']}
def number(v,lo=None,hi=None):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):return None
    if lo is not None and v<lo or hi is not None and v>hi:return None
    return v
def pairdiff(g,hkey,akey=None,lo=0,hi=1):
    h=number(g.get('home_stats',{}).get(hkey),lo,hi)
    a=number(g.get('away_stats',{}).get(akey or hkey),lo,hi)
    return None if h is None or a is None else h-a
def match_expanded(rows,key,available,receipt):
    exact=[]
    for g in rows:
        try:
            k=identity(dict(g,start_utc=g['date']));cx=g['scoreboard_context']
            if k==key and identity(cx)==key and cx['state']=='pre' and dt(cx['observed_utc'])<=dt(receipt['captured_utc'])<=available:return g
        except (KeyError,ValueError,TypeError):pass
    return None
def h2h_prior(history,key,available):
    sport,event,home,away,start=key; known={}
    for r in history:
        try:
            k=identity(r)
            if k[0]!=sport or k[1]==event or {k[2],k[3]}!={home,away} or k[-1]>=available or r['state']!='post' or r['source']!='ESPN final scoreboard':continue
            h,a=number(r['home_score'],0),number(r['away_score'],0)
            if h is None or a is None or h==a:continue
            winner=k[2] if h>a else k[3]
            v=int(winner==home)
            if k in known and v!=known[k]:return None,None
            known[k]=v
        except (ValueError,KeyError,TypeError):continue
    n=len(known)
    return n,(sum(known.values())+.5*5)/(n+5)-.5 if n>=3 else None
def ownmetrics(rows,key):
    # Directional signal excludes zero/tied differences; no probability is supplied for it.
    actual=[r for r in rows if r['features'].get(key) is not None and abs(r['features'][key])>1e-12]
    n=len(actual); feature_n=sum(r['features'].get(key) is not None for r in rows)
    nulls=dict(available=feature_n,non_tied=n,baseline=None,directional_correct=None,directional_accuracy=None,delta_accuracy=None)
    if not n:return nulls
    good=sum((r['features'][key]>0)==bool(r['y']) for r in actual)
    b=metrics(actual,'p')
    return dict(available=feature_n,non_tied=n,baseline=b,directional_correct=good,directional_accuracy=good/n,delta_accuracy=good/n-b['accuracy'])
def main():
    manifest=json.load(open(sys.argv[1])); cache=sys.argv[2]; asof=dt(sys.argv[3]); target=Path(sys.argv[4])
    pairs=[read_pair(r,cache) for r in manifest]
    pairs=[p for p in pairs if p[0]<=asof]
    refs={p[3]:p for p in pairs};rows,qa=assemble(pairs);rows=[r for r in rows if r['label_available']<=asof]
    results=[]
    for r in rows:
        available,receipt,snap,path=refs[r['prediction_receipt']]
        key=(r['sport'],r['event_id'],r['home_id'],r['away_id'],r['start'])
        g=match_expanded(snap['expanded']['games'],key,available,receipt) if fresh(receipt,'expanded',available) else None
        features={}
        h2hn,h2h=h2h_prior(snap['history']['games'],key,available) if fresh(receipt,'history',available) else (None,None)
        features['h2h_shrunk_min3']=h2h
        if g:
            # Distinct feature interpretations by sport; no pooled weight or fit.
            features['last5_win_pct_diff']=pairdiff(g,'last_5_win_pct')
            features['last10_win_pct_diff']=pairdiff(g,'last_10_win_pct')
            features['venue_splits_diff']=pairdiff(g,'home_win_pct','away_win_pct') if g.get('neutral_site') is False else None
            # schedule proxy only; a longer interval is not proven better rest, esp. football bye weeks
            features['rest_hours_diff']=pairdiff(g,'hours_since_last_start',lo=0,hi=None)
            if r['sport']=='NBA':features['basketball_raw_margin_diff']=pairdiff(g,'avg_margin',lo=None,hi=None)
            elif r['sport']=='NHL':features['hockey_raw_goal_margin_diff']=pairdiff(g,'avg_margin',lo=None,hi=None)
            elif r['sport']=='NFL':features['football_raw_point_margin_diff']=pairdiff(g,'avg_margin',lo=None,hi=None)
            elif r['sport']=='NCAAF':features['college_football_raw_point_margin_diff']=pairdiff(g,'avg_margin',lo=None,hi=None)
            elif r['sport']=='NCAAB':features['college_basketball_raw_margin_diff']=pairdiff(g,'avg_margin',lo=None,hi=None)
        results.append(dict(sport=r['sport'],event_id=r['event_id'],home_id=r['home_id'],away_id=r['away_id'],start=r['start'].isoformat(),p=r['p'],y=r['y'],model_sha256=r['model_sha256'],forecast_receipt=path,published=available.isoformat(),expanded_available=bool(g),h2h_prior_n=h2hn,features=features))
    report={'scope':'receipt-published eligible first forecasts with subsequent verified final label; feature lineage inside provider still uncertified; no new probabilities/fitting; comparative direction diagnostic only','as_of':asof.isoformat(),'manifest_pairs':len(pairs),'counts':qa,'sport_reports':{},'records':results}
    for sport in SPORTS:
        z=[r for r in results if r['sport']==sport]
        fs=sorted(set(k for r in z for k in r['features']))
        report['sport_reports'][sport]={'matched':len(z),'expanded_receipt_matched':sum(r['expanded_available'] for r in z),'h2h_any':sum(bool(r['h2h_prior_n']) for r in z),'h2h_min3':sum((r['h2h_prior_n'] or 0)>=3 for r in z),'h2h_max':max([r['h2h_prior_n'] or 0 for r in z],default=0),'diagnostics':{f:ownmetrics(z,f) for f in fs},'unavailable_sport_specific_metrics':SPECIFIC[sport],'baseline':metrics(z,'p')}
    target.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(report['sport_reports'],indent=2))
if __name__=='__main__':main()
