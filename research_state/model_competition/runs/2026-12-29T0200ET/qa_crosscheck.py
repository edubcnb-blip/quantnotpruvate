#!/usr/bin/env python3
"""Verify independent outputs versus role05/06; does not train or use network."""
import argparse,json,hashlib,math
from pathlib import Path
from datetime import datetime
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gitblob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def event(r):return str(r['sport']),str(r['event_id']),datetime.fromisoformat(r['start_utc']),str(r.get('home_id')),str(r.get('away_id'))
def main(d):
    a=d/'agent05'; b=d/'agent06'; q=d/'agent07'
    qa,other=read(q/'qa_replay.json'),read(b/'champion_replay_actual.json')
    compared=0
    for stage,x in qa['cohorts'].items():
        y=other['cohorts'][stage]
        assert x['replayed']==other['replay'][stage]['replayed']==x['exact_matches_1e_10']
        collections=[(x['aggregate_diagnostic'],y['metrics'],x['block_ci95'],y['day_block_ci95'])]
        collections.extend((x['by_sport'][sp]['metrics'],y['by_sport'][sp]['metrics'],x['by_sport'][sp]['block_ci95'],y['by_sport'][sp]['day_block_ci95']) for sp in x['by_sport'])
        for u,v,c,z in collections:
            for m in ('n','utc_days','log_loss','brier','accuracy','ece_10','no_calls'):
                assert abs(u[m]-v[m])<1e-12;compared+=1
            for m in ('log_loss','brier','accuracy'):
                for i in (0,1):
                    assert abs(c[m][i]-z[m][i])<1e-12;compared+=1
    assert compared==156
    exact={}
    for left,right in [('qa_fixed_form.json','fixed_form_diagnostic_v1.0.json'),('qa_capture_v1_grade.json','prospective_v1_grade_v1.0.json'),('qa_legacy_v2_grade.json','legacy_v2_grade_v1.0.json')]:
        x,y=read(q/left),read(a/right); x.pop('graded_utc',None);y.pop('graded_utc',None)
        assert x==y and x['strict_score'] is None
        exact[left]={"matches_role05_except_execution_timestamp":True,"same_bytes":(q/left).read_bytes()==(a/right).read_bytes()}
    pinned={a/'agent05_form_challenger.py':('92d62140c372e2786340a5427418c8806968c0ca27b6fed591c2e5225a6e1b46','40ed3bec7cb76d4d01e20241f46005abb53563a7'),a/'agent05_prospective_capture.py':('9718eba4d527dc36b4b6f7603d7b33961dade06eef6797baa06868316e0608fb','fc4ddabed04eeceebe1901e97aaa0f9dbde89f06'),a/'capture_20261227T172756Z.json':('efe8d394e8a1070a07c96a1ad9217ca1b7b946a2c36853c2324762f13350c4a1','ac93f244869f46a01927f1edc8ed58f23bd88747'),a/'inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json':('24402c89e356c5722b7ff25fa5dc59b42b1fb012846f9a213ff10f1a92f24015',None)}
    for p,(s,g) in pinned.items():
        assert sha(p)==s and (g is None or gitblob(p)==g)
    cap1,cap2=read(a/'capture_20261227T172756Z.json'),read(a/'inputs/OmniQuant_Agent05_ShadowCapture_2026-12-27.json')
    errs=[]; ages=[]
    for r in cap2['forecasts']:
        h=(r['home_sample']*r['home_win_pct']+2)/(r['home_sample']+4)
        aw=(r['away_sample']*r['away_win_pct']+2)/(r['away_sample']+4)
        p=h*(1-aw)/(h*(1-aw)+aw*(1-h));errs.append(abs(p-r['p_home']))
    assert len(errs)==140 and max(errs)<=1e-15
    common={event(r) for r in cap1['forecasts']}&{event(r) for r in cap2['forecasts']}
    assert len(common)==2
    for r in cap1['forecasts']:
        ms=r['market']; age=(datetime.fromisoformat(r['captured_utc'])-datetime.fromisoformat(ms['observed_utc'])).total_seconds()
        ages.append({"sport":r['sport'],"event_id":r['event_id'],"quote_age_seconds":age,"bookmaker_update_present":ms['bookmaker_updated_utc'] is not None,"age_within_strict_1800s":age<=1800})
    assert not any(x['age_within_strict_1800s'] for x in ages)
    assert (q/'feedback_independent.json').read_bytes()==(b/'feedback_result.json').read_bytes()
    out={"champion_metrics_and_ci_fields_compared":compared,"tolerance":1e-12,"role05_output_checks":exact,
        "legacy_formula_check":{"n":len(errs),"max_abs_error":max(errs),"proves_original_v2_source_hash":False},
        "overlapping_full_identity_events":len(common),"overlapping_event_ids":[str(x[1]) for x in sorted(common)],
        "scoreboard_diagnostic_quote_pairs":2,"strict_1800s_quote_pairs":0,"quote_audit":ages,
        "feedback_byte_identical":True,"feedback_sha256":sha(q/'feedback_independent.json'),
        "strict_competition_pairs":0,"strict_score":None,"promotion_eligible":False}
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dated_workspace',type=Path)
    main(p.parse_args().dated_workspace)
