#!/usr/bin/env python3
"""Classify raw archive exclusions without changing pinned supervised feedback or fitting anything."""
import argparse,json,hashlib,math
from collections import Counter,defaultdict
from datetime import timedelta
from pathlib import Path
from supervised_feedback import read_pair, fresh, identity, probability, dt, SHA, assemble
SOURCE_SHA="dc84196d5cff4ae10aae21bc44accf34dd815e4b128196281753803eb2fc78e1"
MANIFEST_SHA="daa90d2921340a47106182423b9dbdc30256587db128970d71278125b9c75564"
def reason(error):
    return type(error).__name__+":"+str(error)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest");p.add_argument("cache");p.add_argument("output");a=p.parse_args()
    assert hashlib.sha256(Path(__file__).with_name("supervised_feedback.py").read_bytes()).hexdigest()==SOURCE_SHA
    b=Path(a.manifest).read_bytes(); assert hashlib.sha256(b).hexdigest()==MANIFEST_SHA
    manifest=json.loads(b); pairs=[read_pair(x,a.cache) for x in manifest]
    invalid_forecast=Counter(); invalid_labels=Counter(); invalid_label_sport=defaultdict(Counter); bad_forecast_ids=defaultdict(set);bad_label_ids=defaultdict(set); rejected=Counter();freshness=Counter()
    for available,receipt,snap,path in pairs:
        if fresh(receipt,"outcomes",available):
            freshness["fresh_outcome_pairs"]+=1
            for r in snap["outcomes"]["predictions"]:
                try:
                    k=identity(r);start=k[-1];cutoff=dt(r["cutoff_utc"]);predicted,observed=dt(r["prediction_utc"]),dt(r["observed_utc"]);probability(r)
                    if r["status"]!="RESEARCH_FORECAST" or r["mode"]!="TRACK_ONLY" or r["model_version"]!="v1.6_raw" or not SHA.fullmatch(r["model_sha256"]):rejected["status_mode_version_or_model_hash"]+=1
                    elif not start-timedelta(hours=4)<=predicted<=observed<=available:rejected["prediction_observation_window"]+=1
                    elif available>cutoff:rejected["publication_after_cutoff"]+=1
                    elif cutoff>start-timedelta(hours=1):rejected["cutoff_after_t60"]+=1
                except (KeyError,ValueError,TypeError) as e:
                    why=reason(e);invalid_forecast[why]+=1;bad_forecast_ids[why].add((str(r.get("sport")),str(r.get("event_id"))))
        else:freshness["outcomes_nonfresh"]+=1
        if fresh(receipt,"history",available):
            freshness["fresh_history_pairs"]+=1
            for r in snap["history"]["games"]:
                try:
                    k=identity(r);h,x=float(r["home_score"]),float(r["away_score"])
                    # Exact exception-generating expressions match pinned code.
                    _=(r["state"]!="post" or r["source"]!="ESPN final scoreboard" or k[-1]>=available or not math.isfinite(h) or not math.isfinite(x) or min(h,x)<0 or h==x or h%1 or x%1)
                except (KeyError,ValueError,TypeError) as e:
                    why=reason(e);invalid_labels[why]+=1;invalid_label_sport[str(r.get("sport"))][why]+=1;bad_label_ids[why].add((str(r.get("sport")),str(r.get("event_id"))))
        else:freshness["history_nonfresh"]+=1
    seedrows,seedcounts=assemble(pairs[:60]);rows,counts=assemble(pairs)
    assert sum(rejected.values())==counts["forecast_rejected"] and sum(invalid_forecast.values())==counts["forecast_invalid"] and sum(invalid_labels.values())==counts["label_invalid"]
    out={"source_sha256":SOURCE_SHA,"manifest_sha256":MANIFEST_SHA,"freshness":dict(freshness),"forecast_rejection_first_reason":dict(rejected),"forecast_invalid_first_exception":dict(invalid_forecast),"label_invalid_first_exception":dict(invalid_labels),"label_invalid_by_sport":{k:dict(v) for k,v in invalid_label_sport.items()},"unique_event_ids_impacted_by_forecast_exception":{k:len(v) for k,v in bad_forecast_ids.items()},"unique_event_ids_impacted_by_label_exception":{k:len(v) for k,v in bad_label_ids.items()},"seed_only_assembly":dict(seedcounts),"seed_only_matched_per_sport":dict(Counter(r["sport"] for r in seedrows)),"full_assembly":dict(counts),"full_matched_per_sport":dict(Counter(r["sport"] for r in rows)),"warning":"Occurrence counts repeat archive snapshots; not independent games. IDs dedupe sport+event, and an event with one invalid historical revision may be successfully labeled later. No model or gates changed."}
    Path(a.output).write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()
