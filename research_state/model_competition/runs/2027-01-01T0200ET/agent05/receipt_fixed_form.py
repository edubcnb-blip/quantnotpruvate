#!/usr/bin/env python3
"""Read-only independent fixed-form diagnostic on verified public pregame receipt rows.
Uses pinned common ingestion, not Agent06 model/scoring code. No training; no shared
learned sport weights; no odds/ROI/drawdown, original V4 recovery or official scoring.
"""
import argparse,collections,hashlib,json,math,pathlib,random,sys,unittest
from datetime import timedelta
import agent05_form_challenger as form
P=pathlib.Path(__file__).resolve().parent
FEEDBACK_SOURCE_SHA='dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1'
pinned_module=P/'../../dec31/agent06/supervised_feedback.py'
if hashlib.sha256(pinned_module.read_bytes()).hexdigest()!=FEEDBACK_SOURCE_SHA:raise RuntimeError('pinned module mismatch')
sys.path.insert(0,str(pinned_module.parent))
from supervised_feedback import read_pair,assemble,fresh,identity,dt
SPORTS=('NBA','NHL','NFL','NCAAF','NCAAB')
SPECIFIC={
 'NBA':['opponent/pace-adjusted offense/defense','possessions','eFG','turnover rate','rebound rate','free-throw rate','lineup/minutes/injury availability'],
 'NHL':['5v5 xG for/against','shot quality/volume','confirmed/projected goalie','GSAx/save quality','PP/PK','travel'],
 'NFL':['EPA/play','success rate','QB efficiency/availability','pressure/sacks','turnovers','explosive plays','special teams','weather'],
 'NCAAF':['opponent-adjusted efficiency/EPA and success/explosiveness','schedule/conference strength','QB/roster availability','bowl transfers/opt-outs','coaching'],
 'NCAAB':['opponent-adjusted offense/defense','eFG','turnover rate','offensive rebounding rate','free-throw rate','tempo','opponent tier','roster availability']}
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def uniq(rows,key,field='start_utc'):
    matches=[]
    for r in rows:
        try:
            if identity(dict(r,start_utc=r[field]))==key:matches.append(r)
        except (KeyError,TypeError,ValueError):pass
    if len(matches)!=1:raise ValueError('nonunique exact row')
    return matches[0]
def exact_context(snap,receipt,pub,key):
    if not fresh(receipt,'expanded',pub):return None
    try:
        r=uniq(snap['expanded']['games'],key,'date')
        cx=r['scoreboard_context']
        if identity(cx)!=key or cx['state']!='pre' or dt(cx['observed_utc'])>dt(receipt['captured_utc']):return None
        return r
    except (KeyError,TypeError,ValueError):return None
def numeric(v,lo=None,hi=None):
    if not form.number(v) or lo is not None and v<lo or hi is not None and v>hi:return None
    return float(v)
def diff(g,k1,k2=None,lo=0,hi=1):
    if not g:return None
    h=numeric(g.get('home_stats',{}).get(k1),lo,hi);a=numeric(g.get('away_stats',{}).get(k2 or k1),lo,hi)
    return None if h is None or a is None else h-a
def h2h(history,key,pub):
    """From verified final receipt publication times (not final-start proxy); 24h embargo."""
    sport,event,home,away,start=key
    eligible=[(k,score) for k,(t,score) in history.items() if k[0]==sport and k[1]!=event and k[-1]<pub and t<=pub-timedelta(hours=24) and {k[2],k[3]}=={home,away}]
    eligible.sort(key=lambda x:x[0][-1]);eligible=eligible[-5:]
    n=len(eligible);w=sum((k[2] if h>a else k[3])==home for k,(h,a) in eligible)
    return n,(w+2)/(n+4) if n>=3 else None
def collect_history(pairs):
    history={}; conflict=set()
    for pub,receipt,snap,path in sorted(pairs,key=lambda x:x[0]):
        if not fresh(receipt,'history',pub):continue
        for r in snap['history']['games']:
            try:
                key=identity(r)
                h,a=numeric(r['home_score'],0),numeric(r['away_score'],0)
                if h is None or a is None or h==a or h%1 or a%1 or key[-1]>=pub or r['state']!='post' or r['source']!='ESPN final scoreboard':continue
                if key in history and history[key][1]!=(h,a):conflict.add(key)
                history.setdefault(key,(pub,(h,a)))
            except (KeyError,TypeError,ValueError):pass
    return {k:v for k,v in history.items() if k not in conflict}
def directional(rows,feature):
    available=[r for r in rows if r['features'].get(feature) is not None]
    nonzero=[r for r in available if abs(r['features'][feature])>1e-12]
    c=sum((r['features'][feature]>0)==bool(r['y']) for r in nonzero)
    return {'available':len(available),'non_tied':len(nonzero),'direction_correct':c,'accuracy':c/len(nonzero) if nonzero else None,'same_games_champion':form.metrics(nonzero,'champion'),'same_games_fixed_form':form.metrics(nonzero,'challenger'),'note':'Directional sign only; no probability, no weights, no fit.'}
def intervals(rows,seed=20261231,n=2000):
    """Descriptive fixed-form minus Champion day-cluster bootstrap (no promotion test)."""
    days=collections.defaultdict(list)
    for r in rows:days[r['day']].append(r)
    if len(days)<2:return None
    def contrib(r):
        a,b,y=r['challenger'],r['champion'],r['y']
        ac=lambda p:.5 if p==.5 else int((p>.5)==bool(y))
        ll=lambda p:-math.log(max(form.EPS,min(1-form.EPS,p if y else 1-p)))
        return (ac(a)-ac(b),(a-y)**2-(b-y)**2,ll(a)-ll(b))
    z=[(len(v),tuple(sum(x[i] for x in map(contrib,v)) for i in range(3))) for v in days.values()]
    rng=random.Random(seed); vals=[[],[],[]]
    for _ in range(n):
        pick=rng.choices(z,k=len(z));total=sum(k for k,v in pick)
        for i in range(3):vals[i].append(sum(v[i] for k,v in pick)/total)
    return {name:[sorted(v)[int(.025*n)],sorted(v)[int(.975*n)-1]] for name,v in zip(('accuracy_delta','brier_delta','log_loss_delta'),vals)}
def read(manifest,cache,asof,expected):
    if sha(manifest)!=expected:raise ValueError('manifest SHA mismatch')
    m=json.loads(pathlib.Path(manifest).read_bytes())
    # Never trigger another network fetch: require existing bytes in verified archive cache.
    for entry in m:
        ts,commit,path=entry['verification_log'].split()[0],entry['verification_log'].split()[2],entry['verification_log'].split()[3]
        for f in [path,path+'.gz']:
            if not (pathlib.Path(cache)/commit/f).exists():raise FileNotFoundError(f'cached public receipt missing: {f}')
    pairs=[x for x in (read_pair(r,cache) for r in m) if x[0]<=asof]
    refs={p[3]:p for p in pairs}
    if len(refs)!=len(pairs):raise ValueError('duplicate receipt path')
    history=collect_history(pairs)
    matching,counts=assemble(pairs);records=[];errors=collections.Counter()
    for row in matching:
        try:
            if row['model_sha256']!=form.CHAMPION or row['sport'] not in SPORTS:raise ValueError('Champion hash')
            pub,receipt,snap,path=refs[row['prediction_receipt']]
            labelpub,lreceipt,lsnap,lpath=refs[row['final_receipt']]
            key=(row['sport'],row['event_id'],row['home_id'],row['away_id'],row['start'])
            r=uniq(snap['outcomes']['predictions'],key)
            label=uniq(lsnap['history']['games'],key)
            cutoff=dt(r['cutoff_utc']); predicted=dt(r['prediction_utc']); observed=dt(r['observed_utc'])
            if not (pub==row['prediction_available']<=cutoff<=key[-1]-timedelta(hours=1) and dt(snap['outcomes']['generated_utc'])<=pub and key[-1]-timedelta(hours=4)<=predicted<=observed<=pub and key[-1]<labelpub==row['label_available']<=asof and fresh(receipt,'outcomes',pub) and fresh(lreceipt,'history',labelpub)):raise ValueError('clock')
            if label['state']!='post' or label['source']!='ESPN final scoreboard' or label['home_score']==label['away_score'] or int(label['home_score']>label['away_score'])!=row['y']:raise ValueError('label')
            p=form.archived_pred(r,form.stamp(snap['outcomes']['model_source_latest_utc'])+timedelta(hours=24),locked=True)
            if r['raw_home_probability']!=row['p']:raise ValueError('probability mismatch')
            context=exact_context(snap,receipt,pub,key)
            hn,hp=h2h(history,key,pub)
            fs={'last5':diff(context,'last_5_win_pct'),'last10':diff(context,'last_10_win_pct'),
                'venue':diff(context,'home_win_pct','away_win_pct') if context and context.get('neutral_site') is False else None,
                'rest_hours':diff(context,'hours_since_last_start',lo=0,hi=None),
                'h2h_shrunk_min3':None if hp is None else hp-.5}
            fs[{'NBA':'raw_basketball_margin','NHL':'raw_goal_margin','NFL':'raw_football_margin','NCAAF':'raw_college_football_margin','NCAAB':'raw_college_basketball_margin'}[row['sport']]]=diff(context,'avg_margin',lo=None,hi=None)
            records.append(dict(sport=key[0],event_id=key[1],home_id=key[2],away_id=key[3],start=key[-1].isoformat(),day=key[-1].date().isoformat(),forecast_published=pub.isoformat(),label_published=labelpub.isoformat(),forecast_receipt=path,label_receipt=lpath,y=row['y'],champion=row['p'],challenger=p,expanded_available=context is not None,h2h_n=hn,features=fs))
        except (KeyError,TypeError,ValueError,OverflowError) as exc:errors[str(exc)]+=1
    report={'scope':'SEPARATE_FIXED_FORM_RECEIPT_PUBLISHED_DIAGNOSTIC_NO_FIT','point_in_time_limitation':'Exact receipt first publication/label proven; provider source feature clocks and original model training lineage not certified; not strict official original competition. No fitted shared or league weights, no live routing.','manifest_sha256':expected,'fixed_form_model_sha256':sha(P/'agent05_form_challenger.py'),'ingestion_source_sha256':FEEDBACK_SOURCE_SHA,'as_of':asof.isoformat(),'archive_counts':counts,'actual_replay_n':len(records),'excluded':dict(errors),'strict_original_pairs':0,'roi':None,'drawdown':None,'promotion_eligible':False,'sports':{},'records':records}
    for s in SPORTS:
        r=[x for x in records if x['sport']==s]
        fs=sorted({k for x in r for k in x['features']})
        report['sports'][s]={'comparison':form.compare(r),'day_bootstrap_ci95_fixed_minus_champion':intervals(r),'expanded_receipt_matched':sum(x['expanded_available'] for x in r),'h2h_any':sum(x['h2h_n']>0 for x in r),'h2h_min3':sum(x['h2h_n']>=3 for x in r),'direction_signs':{k:directional(r,k) for k in fs},'unverified_advanced_groups':SPECIFIC[s]}
    return report
class Tests(unittest.TestCase):
    def test_h2h_embargo(self):
        start=dt('2027-01-01T18:00:00Z');p=start-timedelta(hours=2);k=('NBA','E','A','B',start)
        events={('NBA',str(i),'A','B',p-timedelta(hours=49+i)):(p-timedelta(hours=25+i),(100,90)) for i in range(3)}
        ignored=('NBA','late','A','B',p-timedelta(hours=30));events[ignored]=(p-timedelta(hours=23),(120,90))
        events[('NHL','other','A','B',p-timedelta(hours=50))]=(p-timedelta(hours=30),(4,2))
        self.assertEqual(h2h(events,k,p),(3,5/7))
    def test_h2h_min(self):
        t=dt('2027-01-01T12:00:00Z');k=('NBA','E','A','B',t)
        hist={('NBA','old','B','A',t-timedelta(days=3)):(t-timedelta(days=2),(100,90))}
        self.assertEqual(h2h(hist,k,t-timedelta(hours=2)),(1,None))
    def test_missing_not_zero(self):
        self.assertIsNone(diff(None,'last_5_win_pct'))
        self.assertIsNone(diff({'home_stats':{'a':.5}},'a'))
    def test_direction_not_probability(self):
        rows=[dict(features={'f':.2},y=1,champion=.6,challenger=.4),dict(features={'f':0},y=0,champion=.2,challenger=.2),dict(features={},y=0,champion=.3,challenger=.1)]
        r=directional(rows,'f');self.assertEqual((r['available'],r['non_tied'],r['direction_correct']),(2,1,1))
    def test_duplicate_rejected(self):
        t=dt('2027-01-01T12:00:00Z');r={'sport':'NBA','event_id':'1','home_id':'h','away_id':'a','start_utc':t.isoformat()}
        with self.assertRaises(ValueError):uniq([r,r],identity(r))
    def test_cluster_ci_small(self):
        self.assertIsNone(intervals([{'day':'x','challenger':.7,'champion':.3,'y':1}]))
def main():
    q=argparse.ArgumentParser(description=__doc__);q.add_argument('--self-test',action='store_true');q.add_argument('--manifest');q.add_argument('--manifest-sha256');q.add_argument('--cache');q.add_argument('--as-of');q.add_argument('--output')
    a=q.parse_args()
    if a.self_test:raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful())
    if not all((a.manifest,a.manifest_sha256,a.cache,a.as_of,a.output)):q.error('missing inputs')
    report=read(a.manifest,a.cache,dt(a.as_of),a.manifest_sha256)
    pathlib.Path(a.output).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))
if __name__=='__main__':main()
