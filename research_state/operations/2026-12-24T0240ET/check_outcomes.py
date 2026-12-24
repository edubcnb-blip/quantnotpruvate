#!/usr/bin/env python3
"""Read-only Champion data integrity and freshness audit; standard library only.
Usage: python check_outcomes.py --outcomes public/outcome_predictions.json
Use --as-of for an immutable historical snapshot. Nonzero exit means a gate failed.
No network, API, deployment, training, or model changes.
"""
import argparse, collections, datetime as dt, hashlib, json, math, sys
from pathlib import Path
UTC=dt.timezone.utc
def parse(x):
    try:
        v=dt.datetime.fromisoformat(str(x).replace("Z","+00:00"))
        return v.astimezone(UTC) if v.tzinfo is not None else None
    except (ValueError, TypeError): return None
def audit(path, as_of, max_age):
    raw=path.read_bytes(); p=json.loads(raw)
    generated=parse(p.get("generated_utc"))
    age=(as_of-generated).total_seconds()/60 if generated else None
    integrity={}
    for key in ('predictions','results','locked_results'):
        rows=p.get(key,[]); ids=set(); counts=collections.Counter()
        for r in rows:
            ident=(r.get('sport'),str(r.get('event_id')),parse(r.get('start_utc')))
            if ident in ids: counts['duplicate']+=1
            ids.add(ident)
            if not ident[0] or ident[1]=='None' or not ident[2]: counts['missing_identity']+=1
            if r.get('model_sha256')!=p.get('model_sha256'): counts['wrong_hash']+=1
            h,a=r.get('raw_home_probability'),r.get('raw_away_probability')
            if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and 0<=v<=1 for v in [h,a]) or (isinstance(h,(int,float)) and isinstance(a,(int,float)) and abs(h+a-1)>1e-9):
                counts['bad_probability']+=1; continue
            if r.get('predicted_winner') != (r.get('home') if h>=a else r.get('away')): counts['winner_mismatch']+=1
        integrity[key]={'rows':len(rows),'issues':dict(counts)}
    locks=collections.Counter(); late=[]
    for r in p.get('locked_results',[]):
        start,obs,cutoff,confirm,pred=map(parse,[r.get('start_utc'),r.get('observed_utc'),r.get('cutoff_utc'),r.get('lock_confirmed_utc'),r.get('prediction_utc')])
        locks['rows']+=1
        if start and cutoff and (start-cutoff).total_seconds()==3600: locks['current_t60']+=1
        elif start and cutoff and (start-cutoff).total_seconds()==1800: locks['legacy_t30']+=1
        if obs and cutoff and obs<=cutoff: locks['observed_by_recorded_cutoff']+=1
        if obs and start and obs<=start-dt.timedelta(hours=1): locks['observed_by_actual_t60']+=1
        if not confirm: locks['no_confirmation']+=1
        elif start and cutoff and obs and pred and pred<=obs<=confirm<=cutoff and confirm<=start-dt.timedelta(hours=1): locks['timely_confirmation']+=1
        elif cutoff and confirm>cutoff:
            locks['late_confirmation']+=1; late.append((confirm-cutoff).total_seconds()/60)
        else: locks['unverifiable_confirmation']+=1
        if confirm and start and confirm>start: locks['confirmed_after_start']+=1
    for k in ['timely_confirmation','no_confirmation','late_confirmation','confirmed_after_start']:
        locks.setdefault(k,0)
    gate={
      'fresh_snapshot': age is not None and -1<=age<=max_age,
      'champion_version':p.get('model_version')=='v1.6_raw',
      'valid_unique_forecasts':all(not x['issues'] for x in integrity.values()),
      'lock_records_present':locks['rows']>0,
      'all_recorded_candidates_precutoff':locks['rows']>0 and locks['observed_by_recorded_cutoff']==locks['rows'],
      'all_locks_confirmed_by_cutoff':locks['rows']>0 and locks['timely_confirmation']==locks['rows'],
      'production_certified':p.get('production_certified') is True,
      'calibrated':p.get('calibrated') is True,
    }
    return {'limitations':'Operational diagnostic only; independent training, point-in-time features, odds and final identity provenance not certified.','source_sha256':hashlib.sha256(raw).hexdigest(),'generated_utc':p.get('generated_utc'),'as_of':as_of.isoformat(),'snapshot_age_minutes':age,'model_sha256':p.get('model_sha256'),'mode':p.get('mode'),'integrity':integrity,'locks':dict(locks),'late_confirmation_minutes':{'min':min(late),'max':max(late)} if late else None,'upcoming_by_sport':dict(collections.Counter(r.get('sport') for r in p.get('predictions',[]))),'gates':gate,'passed':all(gate.values())}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--outcomes',type=Path,default=Path('public/outcome_predictions.json'));ap.add_argument('--as-of');ap.add_argument('--max-age-minutes',type=float,default=45);ap.add_argument('--output',type=Path)
    args=ap.parse_args(); as_of=parse(args.as_of) if args.as_of else dt.datetime.now(UTC)
    if not as_of: ap.error('invalid --as-of timezone-aware timestamp')
    report=audit(args.outcomes, as_of, args.max_age_minutes); s=json.dumps(report,indent=2,sort_keys=True)
    print(s)
    if args.output: args.output.write_text(s+'\n')
    sys.exit(0 if report['passed'] else 2)
