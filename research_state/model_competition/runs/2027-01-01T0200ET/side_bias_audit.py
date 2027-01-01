#!/usr/bin/env python3
"""Descriptive, no-fit per-sport designated-side bias for changed observed cohort."""
import json,math,sys,hashlib,unittest
from pathlib import Path
SPORTS=('NBA','NHL','NFL','NCAAF','NCAAB')
def key(r):return (r['sport'],str(r['event_id']),r['start_utc'])
def side(rows):
    if not rows:return {'n':0,'status':'NO_DATA'}
    assert all(r['y'] in (0,1) and 0<r['p']<1 for r in rows)
    n=len(rows)
    home=[r for r in rows if r['p']>.5];away=[r for r in rows if r['p']<.5];ties=n-len(home)-len(away)
    h=sum(r['y'] for r in rows);hc=sum(r['y'] for r in home);ac=sum(1-r['y'] for r in away)
    return {'n':n,'utc_days':len(set(r['day'] for r in rows)),'home_predictions':len(home),'away_predictions':len(away),'ties':ties,'actual_designated_home_wins':h,'home_predictions_correct':hc,'away_predictions_correct':ac,'designated_home_pick_rate':len(home)/n,'designated_home_win_rate':h/n,'home_probability_mean':sum(r['p'] for r in rows)/n,'accuracy':(hc+ac+.5*ties)/n,'brier':sum((r['p']-r['y'])**2 for r in rows)/n,'log_loss':-sum(r['y']*math.log(r['p'])+(1-r['y'])*math.log(1-r['p']) for r in rows)/n}
def run(prior,current):
    a=prior['cohorts']['locked']['records'];b=current['cohorts']['locked']['records']
    old={key(r):r for r in a};new={key(r):r for r in b}
    assert len(old)==len(a) and len(new)==len(b)
    assert all(new[k]==v for k,v in old.items()),'Prior cohort changed; stop'
    delta=[r for k,r in new.items() if k not in old]
    out={'scope':'Descriptive same frozen Champion observed lock cohorts. Home means designated home side, not necessarily actual court/field. New cohort small and not strictly published-lock or paired competition. No inferred causal venue effect or new model weights.','prior_count':len(a),'current_count':len(b),'new_count':len(delta),'sports':{}}
    for s in SPORTS:out['sports'][s]={'prior':side([r for r in a if r['sport']==s]),'new':side([r for r in delta if r['sport']==s]),'current':side([r for r in b if r['sport']==s])}
    return out
class Tests(unittest.TestCase):
    def test_side(self):
        rows=[dict(p=.8,y=1,day='x'),dict(p=.7,y=0,day='x'),dict(p=.2,y=0,day='y')]
        o=side(rows);self.assertEqual((o['home_predictions'],o['away_predictions'],o['actual_designated_home_wins'],o['home_predictions_correct'],o['away_predictions_correct']),(2,1,1,1,1));self.assertAlmostEqual(o['accuracy'],2/3)
    def test_empty_and_tie(self):
        self.assertEqual(side([])['n'],0);self.assertEqual(side([dict(p=.5,y=0,day='x')])['accuracy'],.5)
    def test_prior_mutation_fail_closed(self):
        row=dict(sport='NBA',event_id='1',start_utc='x',day='x',p=.7,y=1)
        with self.assertRaises(AssertionError):run({'cohorts':{'locked':{'records':[row]}}},{'cohorts':{'locked':{'records':[dict(row,y=0)]}}})
if __name__=='__main__':
    if sys.argv[1]=='--self-test':unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        b=[Path(p).read_bytes() for p in sys.argv[1:3]]
        out=run(*(json.loads(x) for x in b));out['source_sha256']=[hashlib.sha256(x).hexdigest() for x in b];print(json.dumps(out,indent=2))
