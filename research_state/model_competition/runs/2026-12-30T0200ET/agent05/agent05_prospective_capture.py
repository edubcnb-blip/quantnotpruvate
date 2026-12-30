#!/usr/bin/env python3
"""Read-only Agent05 research capture and append-only grading for fixed-form v1.
No training, model replacement, betting, provider calls, or production writes.
Run next to the immutable agent05_form_challenger.py (verified SHA required).
Capture consumes verified pinned public outcome/sports JSON and optional prior
captures. Grade consumes an immutable capture and later public historical results.
Actual UTC clock determines capture eligibility. NO_VALUE is never inferred.
"""
import argparse, collections, hashlib, json, math, sys, unittest, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import agent05_form_challenger as fixed

MODEL_SHA='92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46'
ORIGINAL='adaptive_v4_shadow_1'
VERSION='agent05_capture_grade_v1'
def sha(raw): return hashlib.sha256(raw).hexdigest()
def checked(path, expected):
    raw=Path(path).read_bytes()
    if sha(raw)!=expected: raise ValueError('input SHA mismatch: '+str(path))
    return json.loads(raw)
def model_check():
    if sha(Path(fixed.__file__).read_bytes())!=MODEL_SHA: raise ValueError('immutable model source SHA mismatch')
def now(): return datetime.now(timezone.utc)
def event_key(r): return fixed.event(r)
def write(path,obj):
    p=Path(path); raw=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with p.open('xb') as f:
        f.write(raw);f.flush()
    if p.read_bytes()!=raw: raise ValueError('readback mismatch')
    return sha(raw)
def distinct(rows):
    out={}; bad=set()
    for r in rows:
        try: k=event_key(r)
        except (ValueError,TypeError,OverflowError): continue
        bare=k[:2]
        if bare in out: bad.add(bare)
        else: out[bare]=(k,r)
    return {k:r for b,(k,r) in out.items() if b not in bad},bad
def prior_keys(captures):
    seen={}
    for c in captures:
        if c.get('version')!=fixed.VERSION or c.get('model_sha256')!=MODEL_SHA: raise ValueError('prior capture belongs to another model')
        for row in c.get('forecasts',[]):
            k=event_key(row)[:2]
            if k in seen and seen[k]!=row: raise ValueError('conflicting prior immutable forecast')
            seen[k]=row
    return set(seen)
def market(game, capture, start):
    quotes=game.get('moneyline_quotes') or []
    for q in quotes:
        try:
            if q.get('market')!='moneyline' or q.get('timestamp_basis')!='SCOREBOARD_OBSERVATION' or not q.get('bookmaker') or not q.get('source'):continue
            observed=fixed.stamp(q['observed_utc'])
            if not observed<=capture<start or capture-observed>timedelta(hours=1):continue
            h,a=q['decimal_odds_home'],q['decimal_odds_away']
            if not all(fixed.number(v) and v>1 for v in (h,a)):continue
            return {'bookmaker':q['bookmaker'],'source':q['source'],'observed_utc':q['observed_utc'],'bookmaker_updated_utc':q.get('updated_utc'),'decimal_home':h,'decimal_away':a,'no_vig_home':(1/h)/(1/h+1/a),'no_vig_away':(1/a)/(1/h+1/a),'timestamp_basis':q['timestamp_basis']}
        except (ValueError,TypeError,KeyError,OverflowError): continue
    return None
def capture(src,sports,actual,prior=()):
    if (src.get('model_version'),src.get('model_sha256'),src.get('mode'))!=('v1.6_raw',fixed.CHAMPION,'TRACK_ONLY'):raise ValueError('wrong incumbent identity')
    generated=fixed.stamp(src['generated_utc'])
    sports_generated=fixed.stamp(sports['updated_utc'])
    if not generated<=actual or not sports_generated<=actual:raise ValueError('future source export')
    if actual-generated>timedelta(hours=1) or actual-sports_generated>timedelta(hours=1):raise ValueError('stale source export')
    floor=fixed.stamp(src['model_source_latest_utc'])+timedelta(hours=24)
    pred,bad=distinct(src['predictions'])
    games,gbad=distinct([{**g,'event_id':str(g['id']),'start_utc':g['start']} for g in sports['games']])
    already=prior_keys(prior); facts=[]; excluded=collections.Counter({'duplicate_source_identity':len(bad),'duplicate_schedule_identity':len(gbad)})
    for k,r in sorted(pred.items(),key=lambda kv:(kv[0][2],kv[0][:2])):
        start=k[2]; g=games.get(k)
        try:
            if k[:2] in already:raise ValueError('ALREADY_CAPTURED')
            if not start-timedelta(hours=4)<=actual<=start-timedelta(hours=1):raise ValueError('OUTSIDE_ACTUAL_4_TO_1_HOUR_WINDOW')
            if g is None or g.get('status')!='Scheduled':raise ValueError('SCHEDULE_MISSING_OR_NOT_PREGAME')
            if not all(fixed.identity(r.get(s+'_id')) and r[s+'_id']==str(g['teams'][s]['id']) for s in ('home','away')) or r['home_id']==r['away_id']:raise ValueError('TEAM_ID_MISMATCH')
            obs=fixed.stamp(r['observed_utc']); pred_time=fixed.stamp(r['prediction_utc']); cut=fixed.stamp(r['cutoff_utc'])
            if cut!=start-timedelta(hours=1) or not start-timedelta(hours=4)<=obs<=actual<=cut or not pred_time<=obs or actual-obs>timedelta(hours=1):raise ValueError('SOURCE_OBSERVATION_NOT_ELIGIBLE')
            p=fixed.archived_pred(r,floor)
            q=market(g,actual,start)
            facts.append({'sport':k[0],'event_id':k[1],'start_utc':start.isoformat(),'home_id':r['home_id'],'away_id':r['away_id'],'home':r['home'],'away':r['away'],'captured_utc':actual.isoformat(),'source_prediction_utc':r['prediction_utc'],'source_observed_utc':r['observed_utc'],'cutoff_utc':r['cutoff_utc'],'home_sample':r['home_sample'],'away_sample':r['away_sample'],'home_win_pct':r['home_win_pct'],'away_win_pct':r['away_win_pct'],'p_home':p,'p_away':1-p,'champion_home':r['raw_home_probability'],'champion_away':r['raw_away_probability'],'champion_model':r['model'],'champion_sha256':r['model_sha256'],'champion_public_locked':r.get('locked') is True,'market':q,'strict_competition_eligible':False})
        except (ValueError,TypeError,KeyError,OverflowError) as e: excluded[str(e)]+=1
    return {'schema':VERSION,'version':fixed.VERSION,'model_sha256':MODEL_SHA,'original_frozen_status':'BLOCKED_NOT_RECOVERED','captured_utc':actual.isoformat(),'source_generated_utc':src['generated_utc'],'sports_generated_utc':sports['updated_utc'],'mode':'TRACK_ONLY_SHADOW','strict_competition_games':0,'strict_score':None,'promotion_eligible':False,'strict_publication_verified':False,'forecast_count':len(facts),'price_pair_count':sum(r['market'] is not None for r in facts),'by_sport':dict(collections.Counter(r['sport'] for r in facts)),'excluded':dict(excluded),'forecasts':facts}
def grade(cap, finals, actual):
    if cap.get('version') not in (fixed.VERSION,'challenger_form_fixed_v2'): raise ValueError('unrecognized capture version')
    source_capture=fixed.stamp(cap['captured_utc']);final_generated=fixed.stamp(finals['generated_utc'])
    if not source_capture<=actual or not final_generated<=actual:raise ValueError('future capture or result export')
    fi, bad=distinct(finals['games']);by_bare={k[:2] for k in fi}; rows,dup=distinct(cap['forecasts'])
    if dup or len(rows)!=len(cap['forecasts']):raise ValueError('duplicate or invalid capture identity')
    graded=[]; pending=[]; excluded=[]
    for k,r in sorted(rows.items(),key=lambda kv:(kv[0][2],kv[0][:2])):
        try:
            p=r['p_home'];q=r['p_away']
            if not all(fixed.number(v) and 0<=v<=1 for v in (p,q)) or abs(p+q-1)>1e-10:raise ValueError('INVALID_PROBABILITY')
            if not fixed.stamp(r['source_prediction_utc'])<=fixed.stamp(r['source_observed_utc'])<=source_capture<k[2]:raise ValueError('INVALID_CAPTURE_TIME')
            f=fi.get(k)
            if k[:2] in bad or (f is None and k[:2] in by_bare):raise ValueError('AMBIGUOUS_OR_CHANGED_FINAL_IDENTITY')
            if f is None or f.get('state')!='post':
                pending.append({'sport':k[0],'event_id':k[1],'start_utc':k[2].isoformat(),'state':'PENDING_NO_VERIFIED_FINAL'})
                continue
            if not k[2]<final_generated or f.get('source')!='ESPN final scoreboard':raise ValueError('UNVERIFIED_FINAL_SOURCE_OR_TIME')
            if any(not fixed.identity(r.get(s+'_id')) or r[s+'_id']!=f.get(s+'_id') or r[s]!=f.get(s) for s in ('home','away')):raise ValueError('FINAL_TEAM_IDENTITY_MISMATCH')
            hs,as_=f.get('home_score'),f.get('away_score')
            if not all(fixed.number(v) and v>=0 for v in (hs,as_)) or hs==as_:raise ValueError('INVALID_OR_TIED_FINAL')
            y=int(hs>as_)
            row={'sport':k[0],'event_id':k[1],'start_utc':k[2].isoformat(),'day':k[2].date().isoformat(),'home_score':hs,'away_score':as_,'y':y,'challenger':p,'champion':r.get('champion_home'),'market':(r.get('market') or {}).get('no_vig_home'),'final_source':f['source'],'final_export_utc':finals['generated_utc']}
            graded.append(row)
        except (ValueError,TypeError,KeyError,OverflowError) as e:excluded.append({'sport':k[0],'event_id':k[1],'reason':str(e)})
    paired=[r for r in graded if fixed.number(r['champion']) and 0<=r['champion']<=1]
    price_paired=[r for r in paired if fixed.number(r['market']) and 0<=r['market']<=1]
    return {'schema':VERSION,'version':cap['version'],'mode':'TRACK_ONLY_SHADOW','captured_utc':cap['captured_utc'],'graded_utc':actual.isoformat(),'final_export_utc':finals['generated_utc'],'graded_count':len(graded),'pending_count':len(pending),'excluded_count':len(excluded),'paired_count':len(paired),'market_paired_count':len(price_paired),'metrics':{'challenger':fixed.metrics(graded,'challenger'),'paired':fixed.compare(paired),'market_on_common_subset':fixed.metrics(price_paired,'market')},'by_sport':{s:{'challenger':fixed.metrics([r for r in graded if r['sport']==s],'challenger'),'paired':fixed.compare([r for r in paired if r['sport']==s])} for s in fixed.SPORTS},'grades':graded,'pending':pending,'excluded':excluded,'strict_score':None,'roi':None,'drawdown':None,'promotion_eligible':False,'warning':'Separate prospective research diagnostic; historical scores sourced from pinned ESPN exports; no original model, strict competition, verified book fills, or promotion.'}
def params():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('capture')
    for k in ('outcomes','sports','outcomes-sha256','sports-sha256','source-commit','output'):a.add_argument('--'+k,required=True)
    a.add_argument('--prior',action='append',default=[],help='path:sha256; captures of this exact fixed model only')
    a=sub.add_parser('grade')
    for k in ('capture','capture-sha256','finals','finals-sha256','source-commit','output'):a.add_argument('--'+k,required=True)
    sub.add_parser('test')
    return p
class Tests(unittest.TestCase):
    def setUp(self):
        self.t=fixed.stamp('2026-12-27T17:00:00Z')
        self.row={'sport':'NFL','event_id':'X','start_utc':'2026-12-27T20:00:00Z','home':'H','away':'A','home_id':'1','away_id':'2','prediction_utc':'2026-12-27T16:30:00Z','observed_utc':'2026-12-27T16:31:00Z','cutoff_utc':'2026-12-27T19:00:00Z','model_version':'v1.6_raw','model_sha256':fixed.CHAMPION,'model':'RF','mode':'TRACK_ONLY','status':'RESEARCH_FORECAST','home_sample':10,'away_sample':12,'home_win_pct':.7,'away_win_pct':.4,'raw_home_probability':.62,'raw_away_probability':.38}
        self.src={'model_version':'v1.6_raw','model_sha256':fixed.CHAMPION,'mode':'TRACK_ONLY','model_source_latest_utc':'2026-12-01T00:00:00Z','generated_utc':'2026-12-27T16:30:00Z','predictions':[self.row]}
        self.game={'sport':'NFL','id':'X','start':self.row['start_utc'],'teams':{'home':{'id':'1'},'away':{'id':'2'}},'status':'Scheduled','moneyline_quotes':[{'market':'moneyline','timestamp_basis':'SCOREBOARD_OBSERVATION','bookmaker':'example','source':'test','observed_utc':'2026-12-27T16:35:00Z','decimal_odds_home':1.8,'decimal_odds_away':2.1}]}
        self.sports={'updated_utc':'2026-12-27T16:35:00Z','games':[self.game]}
        self.fin={'generated_utc':'2026-12-27T23:00:00Z','games':[{'sport':'NFL','event_id':'X','start_utc':self.row['start_utc'],'home_id':'1','away_id':'2','home':'H','away':'A','home_score':28,'away_score':14,'state':'post','source':'ESPN final scoreboard'}]}
    def cap(self):return capture(self.src,self.sports,self.t)
    def test_capture(self):self.assertEqual((self.cap()['forecast_count'],self.cap()['price_pair_count']),(1,1))
    def test_duplicate_prior(self):self.assertEqual(capture(self.src,self.sports,self.t,[self.cap()])['forecast_count'],0)
    def test_duplicate_source(self):self.src['predictions']*=2;self.assertEqual(self.cap()['forecast_count'],0)
    def test_team_id(self):self.game['teams']['home']['id']='3';self.assertEqual(self.cap()['forecast_count'],0)
    def test_market_missing(self):self.game['moneyline_quotes']=[];self.assertEqual(self.cap()['price_pair_count'],0)
    def test_future_quote(self):self.game['moneyline_quotes'][0]['observed_utc']='2026-12-27T17:01:00Z';self.assertEqual(self.cap()['price_pair_count'],0)
    def test_stale_source(self):
        with self.assertRaises(ValueError):capture(self.src,self.sports,self.t+timedelta(hours=2))
    def test_late_capture(self):
        self.src['generated_utc']=self.sports['updated_utc']='2026-12-27T19:01:00Z'
        self.assertEqual(capture(self.src,self.sports,fixed.stamp('2026-12-27T19:01:00Z'))['forecast_count'],0)
    def test_grade(self):self.assertEqual(grade(self.cap(),self.fin,fixed.stamp('2026-12-28T00:00:00Z'))['paired_count'],1)
    def test_pending(self):self.fin['games']=[];self.assertEqual(grade(self.cap(),self.fin,fixed.stamp('2026-12-28T00:00:00Z'))['pending_count'],1)
    def test_final_mismatch(self):self.fin['games'][0]['home_id']='3';self.assertEqual(grade(self.cap(),self.fin,fixed.stamp('2026-12-28T00:00:00Z'))['excluded_count'],1)
    def test_tie(self):self.fin['games'][0]['home_score']=14;self.assertEqual(grade(self.cap(),self.fin,fixed.stamp('2026-12-28T00:00:00Z'))['excluded_count'],1)
    def test_legacy_no_champion(self):
        c=self.cap();c['version']='challenger_form_fixed_v2';c['forecasts'][0].pop('champion_home')
        r=grade(c,self.fin,fixed.stamp('2026-12-28T00:00:00Z'));self.assertEqual((r['graded_count'],r['paired_count']),(1,0))
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'x.json';write(p,{'x':1})
            with self.assertRaises(FileExistsError):write(p,{'x':2})
    def test_model_hash(self):model_check()
def main():
    a=params().parse_args()
    if a.command=='test':unittest.main(argv=['test'],verbosity=2);return 0
    model_check()
    if a.command=='capture':
        prior=[checked(*q.rsplit(':',1)) for q in a.prior]
        o=checked(a.outcomes,a.outcomes_sha256);s=checked(a.sports,a.sports_sha256)
        report=capture(o,s,now(),prior)
        report['source_sha256']={'outcomes':a.outcomes_sha256,'sports':a.sports_sha256}
    else:
        c=checked(a.capture,a.capture_sha256);f=checked(a.finals,a.finals_sha256)
        report=grade(c,f,now())
        report['source_sha256']={'capture':a.capture_sha256,'finals':a.finals_sha256}
    report['source_commit']=a.source_commit
    print(json.dumps({'file':a.output,'sha256':write(a.output,report),'forecast_count':report.get('forecast_count'),'graded_count':report.get('graded_count'),'pending_count':report.get('pending_count'),'strict_score':None}))
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,KeyError,TypeError,AttributeError,OverflowError) as e:
        print(json.dumps({'status':'BLOCKED_INPUT','error':str(e),'strict_score':None}));sys.exit(2)
