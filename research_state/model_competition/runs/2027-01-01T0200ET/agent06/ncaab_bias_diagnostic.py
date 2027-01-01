"""Analyze NCAAB own archived model concentration and calibration, not causal or a new model."""
import json,sys,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
from supervised_feedback import metrics
from champion_replay import raw_metrics
def by_side(rows):
 if not rows:return None
 def accuracy(a):
  return (sum((r["p"]>.5)==bool(r["y"]) for r in a)/len(a)) if a else None
 def summarize(a):
  if not a:return None
  n=len(a);correct=sum((r["p"]>.5)==bool(r["y"]) for r in a)
  return {'n':n,'correct':correct,'accuracy':correct/n,'mean_p_home':sum(r['p'] for r in a)/n,'actual_home_win_rate':sum(r['y'] for r in a)/n,'mean_pick_confidence':sum(max(r['p'],1-r['p']) for r in a)/n,'brier':metrics(a,'p')['brier'],'log_loss':metrics(a,'p')['log_loss']}
 groups={k:[r for r in rows if rule(r)] for k,rule in [('home_pick',lambda r:r['p']>.5),('away_pick',lambda r:r['p']<.5),('tie',lambda r:r['p']==.5),('confidence_ge_70',lambda r:max(r['p'],1-r['p'])>=.7),('confidence_lt_70',lambda r:max(r['p'],1-r['p'])<.7)]}
 n=len(rows);return {'n':n,'actual_home_wins':sum(r['y'] for r in rows),'home_picks':len(groups['home_pick']),'away_picks':len(groups['away_pick']),'tie':len(groups['tie']),'home_pick_rate':len(groups['home_pick'])/n,'actual_home_win_rate':sum(r['y'] for r in rows)/n,
 'accuracy':metrics(rows,'p')['accuracy'],'brier':metrics(rows,'p')['brier'],'log_loss':metrics(rows,'p')['log_loss'],'always_home_direction_accuracy':sum(r['y'] for r in rows)/n,
 'segments':{k:summarize(v) for k,v in groups.items()}}
def key(r):return (r["sport"],str(r["event_id"]),r["start_utc"])
def rec_key(r):return tuple(str(r[k]) for k in ('sport','event_id','home_id','away_id','start','model_sha256'))
def main():
 old_rep,new_rep,old_rec,new_rec,out=sys.argv[1:]
 old,new,oldr,newr=[json.load(open(x)) for x in (old_rep,new_rep,old_rec,new_rec)]
 a,b=[{key(r):r for r in z['cohorts']['locked']['records'] if r['sport']=='NCAAB'} for z in (old,new)]
 ar,br=[{rec_key(r):r for r in z['records'] if r['sport']=='NCAAB'} for z in (oldr,newr)]
 assert len(a)==len(set(a));assert a.keys()<=b.keys();assert all((b[k]['p'],b[k]['y'])==(v['p'],v['y']) for k,v in a.items())
 added=[b[k] for k in b if k not in a];recadded=[br[k] for k in br if k not in ar]
 # no pooling of overlapping cohorts, pure comparison
 report={'scope':'NCAAB-only archived observed-lock and receipt-published first-forecast diagnostic, no inference that model home concentration caused errors; no new model weights or fit.',
 'input_sha256':{k:hashlib.sha256(Path(x).read_bytes()).hexdigest() for k,x in zip(("prior_replay","current_replay","prior_receipt","current_receipt"),(old_rep,new_rep,old_rec,new_rec))},
 'previous_observed':by_side(list(a.values())),'added_observed':by_side(added),'current_observed':by_side(list(b.values())),'previous_receipt':by_side(list(ar.values())),'added_receipt':by_side(recadded),'current_receipt':by_side(list(br.values())),
 'warning':'current receipt and observed-lock groups overlap and use potentially different forecast times; never pool. No calibrated always-home forecast, only direction baseline. No market score, no ROI/drawdown. Observe schedule, opponent tier and lineup evidence before any sport-specific calibration.'}
 Path(out).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
