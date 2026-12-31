import unittest
from matchup_receipt_diagnostic import *
T='2026-12-30T00:00:00Z'
K=('NBA','10','h','a',dt(T))
P=dt('2026-12-29T22:00:00Z')
R={'captured_utc':'2026-12-29T21:59:00Z'}
def row(sport='NBA',event='10',start=T,observed='2026-12-29T21:58:00Z',state='pre'):
    c=dict(sport=sport,event_id=event,home_id='h',away_id='a',start_utc=start,observed_utc=observed,state=state)
    return dict(sport=sport,event_id=event,home_id='h',away_id='a',date=start,scoreboard_context=c)
def hist(ev,start='2026-12-27T00:00:00Z',sport='NBA',home='h'):
    return dict(sport=sport,event_id=ev,home_id=home,away_id='a' if home=='h' else 'h',start_utc=start,state='post',source='ESPN final scoreboard',home_score=100,away_score=90)
class Evidence(unittest.TestCase):
 def test_exact_match(self):
    a=row();self.assertIs(match_expanded([a],K,P,R),a)
 def test_reject_future_wrong_identity_nonpregame(self):
    for a in [row(observed='2026-12-29T22:01:00Z'),row(sport='NHL'),row(event='11'),row(start='2026-12-30T01:00:00Z'),row(state='in')]:
        self.assertIsNone(match_expanded([a],K,P,R))
 def test_h2h_strict_prior_same_sport(self):
    rows=[hist('1'),hist('2'),hist('3',home='a'),hist('4',sport='NHL'),hist('5',start=T),hist('10')]
    n,q=h2h_prior(rows,K,P);self.assertEqual(n,3);self.assertGreater(q,0)
 def test_h2h_sample_floor(self):
    n,q=h2h_prior([hist('1'),hist('2')],K,P);self.assertEqual(n,2);self.assertIsNone(q)
 def test_h2h_conflict(self):
    a=hist('1');b=dict(a,home_score=80);self.assertEqual(h2h_prior([a,b],K,P),(None,None))
 def test_directional_comparison_same_non_tied(self):
    z=[dict(p=.7,y=1,features={'f':1}),dict(p=.3,y=1,features={'f':0}),dict(p=.8,y=1,features={})]
    q=ownmetrics(z,'f');self.assertEqual(q['available'],2);self.assertEqual(q['non_tied'],1);self.assertEqual(q['baseline']['n'],1);self.assertEqual(q['delta_accuracy'],0)
if __name__=='__main__':unittest.main(verbosity=2)
