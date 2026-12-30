#!/usr/bin/env python3
"""Read-only per-sport proof of archived pre-cutoff matchup context. No training.
Uses already verified durable receipt pairs. Missing fields are not fabricated.
Snapshot context availability is not proof feature caused archived model prediction.
"""
import json,sys,math,collections,hashlib
from datetime import timedelta
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from supervised_feedback import read_pair, fresh, identity, dt, assemble
SPORTS=('NBA','NHL','NFL','NCAAF','NCAAB')
FEATURE_GROUPS={
 'NBA':{'pace_efficiency':('possessions','off_rating','def_rating'),'four_factors':('efg_pct','turnover_pct','off_rebound_pct','free_throw_rate'),'lineup_availability':('starting_lineup','availability')},
 'NHL':{'xg_quality':('xg_for','xg_against','shots_for'),'goaltending':('starting_goalie','goalie_available','gsax'),'special_teams':('power_play_pct','penalty_kill_pct')},
 'NFL':{'epa_success':('epa_per_play','def_epa_per_play','success_rate'),'quarterback':('qb_available','qb_efficiency'),'pressure_turnovers':('pressure_rate','turnover_rate'),'weather_special_teams':('weather_wind','special_teams_rating')},
 'NCAAF':{'epa_success':('epa_per_play','def_epa_per_play','success_rate'),'schedule_strength':('strength_of_schedule','conference_strength'),'qb_roster':('qb_available','talent_rating'),'bowl_context':('bowl_opt_outs','transfer_availability')},
 'NCAAB':{'pace_efficiency':('possessions','off_rating','def_rating'),'four_factors':('efg_pct','turnover_pct','off_rebound_pct','free_throw_rate'),'opponent_tier':('strength_of_schedule','opponent_rating'),'roster_availability':('availability','starting_lineup')},
}
def num(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def context_key(g):
 t=dict(g);t['start_utc']=g.get('date',g.get('start_utc'));return identity(t)
def group_avail(g,keys):
 # Explicit team-level fields only. Unknown/absent is not numeric zero.
 return all(all(k in side and side[k] is not None for k in keys) for side in (g.get('home_stats',{}),g.get('away_stats',{})))
def avail(g):
 h,a=g.get('home_stats') or {},g.get('away_stats') or {}
 return {'recent_form':all(num(z.get(k)) for z in (h,a) for k in ('last_5_win_pct','last_10_win_pct')),
         'rest':all(num(z.get('hours_since_last_start')) for z in (h,a)),
         'venue_splits':num(h.get('home_win_pct')) and num(a.get('away_win_pct')),
         'neutral_site_known':g.get('neutral_site') is not None,
         **{k:group_avail(g,keys) for k,keys in FEATURE_GROUPS[g['sport']].items()}}
def run(manifest,cache,extra_cache):
 rows=[]; failures=[]
 for e in manifest:
  try:
   commit=e['verification_log'].split()[2]; use=cache if (Path(cache)/commit).exists() else extra_cache
   rows.append(read_pair(e,use))
  except Exception as ex:failures.append({'job_id':e.get('job_id'),'reason':str(ex)[:250]})
 labeled,stats=assemble(rows)
 forecasts={(r['sport'],r['event_id'],r['home_id'],r['away_id'],r['start'],r['model_sha256']):r for r in labeled}
 # Match archived contextual records to exact eligible forecast event and identity.
 # Only pre-cutoff availability with timestamped observed context; no future metrics.
 byid={k[:-1]:k for k in forecasts}
 found={}; unmatched=collections.Counter()
 for published,receipt,snap,path in sorted(rows,key=lambda r:r[0]):
  if not fresh(receipt,'expanded',published):continue
  idx={}
  for g in snap.get('expanded',{}).get('games',[]):
   try:
    k=context_key(g); c=g['scoreboard_context']
    assert identity(c)==k and c.get('state')=='pre' and dt(c['observed_utc'])<=published
    idx[k]=g
   except (KeyError,ValueError,AssertionError,TypeError):pass
  for r in snap.get('outcomes',{}).get('predictions',[]):
   try:
    k=identity(r); fk=byid.get(k); cut=dt(r['cutoff_utc']); pred,obs=dt(r['prediction_utc']),dt(r['observed_utc'])
    if not fk or r.get('model_sha256')!=fk[-1] or r.get('status')!='RESEARCH_FORECAST' or not k[-1]-timedelta(hours=4)<=pred<=obs<=published<=cut<=k[-1]-timedelta(hours=1):continue
    if published!=forecasts[fk]['prediction_available'] or path!=forecasts[fk]['prediction_receipt']:continue
    if k not in idx:unmatched[k[0]]+=1;continue
    if fk in found:continue
    found[fk]=avail(idx[k])
   except (KeyError,ValueError,TypeError):pass
 out={}
 for s in SPORTS:
  keys=[k for k in forecasts if k[0]==s]
  matches=[k for k in keys if k in found]
  eligible_labels=matches
  out[s]={'verified_labeled_forecasts':len(keys),'matched_context':len(matches),'matched_context_with_labels':len(eligible_labels),'groups':{g:sum(found[k].get(g,False) for k in matches) for g in ('recent_form','rest','venue_splits','neutral_site_known',*FEATURE_GROUPS[s])},'labeled_groups':{g:sum(found[k].get(g,False) for k in eligible_labels) for g in ('recent_form','rest','venue_splits','neutral_site_known',*FEATURE_GROUPS[s])},'missing_context_occurrences':unmatched[s]}
 return {'scope':'Independent sport coverage only; not feature-effect or promotion evidence. Exact stable identities and verified durable pre-cutoff context. Advanced group field names checked explicitly in team stats; other sources not established. Labels may be newer than fit embargo; no fitting.', 'archive_pairs':len(rows),'assembly_counts':stats,'errors':failures,'sports':out}
if __name__=='__main__':
 manifest=Path(sys.argv[2]).read_bytes()
 out=run(json.loads(manifest),sys.argv[3],sys.argv[4]);out['manifest_sha256']=hashlib.sha256(manifest).hexdigest()
 print(json.dumps(out,indent=2))
