import json, tempfile, pathlib, subprocess, hashlib, copy, sys
from pathlib import Path
p=Path(__file__).resolve().parent.parent / '2026-12-27T0200ET'
gate=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).with_name('check_frozen_challenger_v1_1.py')
evidence=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else p/'challenger_report_v1.0.json'
digest=hashlib.sha256(b'synthetic placeholder bytes; not a model').hexdigest()
champion='60830da5639488c04c56d02defe8fa9e5440e9cc21957eed6cd23fe03be9d338'
manifest=dict(version='adaptive_v4_shadow_1',sha256=digest,trained_utc='2026-12-01T00:00:00Z',training_cutoff_utc='2026-11-30T00:00:00Z')
row=dict(version=manifest['version'],grade='GRADED',status='PAIRED_SHADOW',captured_utc='2026-12-02T17:00:00Z',start_utc='2026-12-02T19:00:00Z',champion_prediction_utc='2026-12-02T16:00:00Z',champion_observed_utc='2026-12-02T16:05:00Z',schedule_observed_utc='2026-12-02T15:00:00Z',graded_utc='2026-12-02T22:00:00Z',trained_utc=manifest['trained_utc'],champion=0.62,adaptive=0.55,sport='NBA',event_id='synthetic-1',home_id='synthetic-home',away_id='synthetic-away',package_sha=digest,champion_sha=champion,actual=1)
results=[]
def test(name, expected_code, expected_pairs, *, m=manifest, rows=None, bundle=True, ev=evidence):
    if rows is None: rows=[row]
    with tempfile.TemporaryDirectory(prefix='oq05_fixture_') as tmp:
        t=Path(tmp)
        if bundle: (t/'bundle.joblib').write_bytes(b'synthetic placeholder bytes; not a model')
        if m is not None: (t/'manifest.json').write_text(json.dumps(m))
        if rows is not False: (t/'ledger.json').write_text(json.dumps(rows))
        epath=ev
        if isinstance(ev, dict):
            epath=t/'evidence.json';epath.write_text(json.dumps(ev))
        proc=subprocess.run([sys.executable,str(gate),'--bundle',str(t/'bundle.joblib'),'--manifest',str(t/'manifest.json'),'--ledger',str(t/'ledger.json'),'--evidence',str(epath)],capture_output=True,text=True)
        try: output=json.loads(proc.stdout)
        except json.JSONDecodeError: output={}
        success=proc.returncode==expected_code and output.get('preliminary_paired_rows')==expected_pairs and output.get('strict_score','MISSING') is None
        results.append(dict(test=name,pass_=success,expected_exit=expected_code,actual_exit=proc.returncode,expected_pairs=expected_pairs,actual_pairs=output.get('preliminary_paired_rows'),status=output.get('status'),strict_score=output.get('strict_score'),error=proc.stderr.strip().splitlines()[-1] if proc.stderr else None))
def alter(**kwargs): return [dict(row,**kwargs)]
test('coherent synthetic prerequisite fixture, never a real replay',0,1)
test('missing bundle',2,0,bundle=False)
test('missing manifest',2,0,m=None)
test('hash mismatch',2,0,m=dict(manifest,sha256='0'*64))
test('wrong version',2,0,m=dict(manifest,version='other'))
test('cutoff after fit',2,0,m=dict(manifest,training_cutoff_utc='2026-12-03T00:00:00Z'))
test('missing ledger',2,0,rows=False)
test('empty ledger',2,0,rows=[])
test('wrong model digest in row',2,0,rows=alter(package_sha='0'*64))
test('wrong champion digest in row',2,0,rows=alter(champion_sha='0'*64))
test('too late capture',2,0,rows=alter(captured_utc='2026-12-02T18:30:00Z'))
test('future observed data',2,0,rows=alter(champion_observed_utc='2026-12-02T17:30:00Z'))
test('post-start schedule observation',2,0,rows=alter(schedule_observed_utc='2026-12-02T20:00:00Z'))
test('early grading',2,0,rows=alter(graded_utc='2026-12-02T18:00:00Z'))
test('invalid probability',2,0,rows=alter(adaptive=1.1))
test('exact duplicate deduplicated',0,1,rows=[row,copy.deepcopy(row)])
test('boolean probability should be invalid',2,0,rows=alter(adaptive=True))
test('unhashable event ID should fail closed with structured output',2,0,rows=alter(event_id=['not','scalar']))
test('malformed evidence should fail closed with structured output',2,0,ev={'backend':[],'metrics':{}})
test('boolean final outcome should be invalid',2,0,rows=alter(actual=True))
test('non-numeric evidence paired count should fail closed',2,0,ev={'backend':{'shadow':{'sports':{'NBA':{'paired':'zero'}}}},'metrics':{}})
test('missing evidence should fail closed',2,0,ev=Path('/nonexistent/oq05_evidence.json'))
for r in results: print(json.dumps(r))
print(json.dumps({'total':len(results),'passed':sum(r['pass_'] for r in results),'failed':sum(not r['pass_'] for r in results),'synthetic_only':True}))

sys.exit(0 if all(r['pass_'] for r in results) else 1)
