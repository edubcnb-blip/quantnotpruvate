"""One-off, no-provider diagnostic for actual upcoming dashboard events.

Never writes dashboard or locked picks; scores unpromoted research candidates
using only cached confirmed finals and saved pregame evidence.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from audit_advanced import examples, lr, gb
from audit_history import merged_history
from audit_context import load as context_load
from audit_boxscores import load as box_load
from outcome_engine import history_frame, utc
from shadow_research import training_examples, fit_models, features as legacy_features, BASE_MODELS
from audit_features import live_features, training_examples as schedule_examples


def compare(snapshot,history,now,evidence=(),boxes=None):
    generated=utc(snapshot.get("generated_utc"))
    now=utc(now)
    if pd.isna(generated) or generated>now or now-generated>pd.Timedelta(hours=2):
        raise ValueError("Stale/invalid dashboard snapshot")
    raws={(str(r["sport"]),str(r["event_id"])):r for r in history}
    hist=history_frame(history).to_dict("records")
    for r in hist:
        src=raws[(str(r["sport"]),str(r["event_id"]))]
        r.update(season=src.get("season"),neutral_site=src.get("neutral_site"))
    contexts={(r["sport"],str(r["event_id"])):r for r in snapshot.get("intelligence",{}).get("predictions",[])}
    games=[]
    for r in snapshot["predictions"]:
        start=utc(r.get("start_utc")); obs=utc(r.get("observed_utc",r.get("prediction_utc")))
        if pd.isna(start) or start<=now or pd.isna(obs) or obs>now or now-obs>pd.Timedelta(hours=12): continue
        if not r.get("home_id") or not r.get("away_id") or r.get("raw_home_probability") is None: continue
        info=contexts.get((r["sport"],str(r["event_id"])),{})
        valid=info.get("validation",{})
        seen=utc(valid.get("scoreboard_source_utc"))
        if valid.get("schedule_verified") and not pd.isna(seen) and seen<=now:
            obs=seen
        games.append(dict(r,date=start,schedule_observed_utc=obs,
                          neutral_site=valid.get("neutral_site")))
    results=[]
    for sport in sorted({r["sport"] for r in games}):
        past=[r for r in hist if r["sport"]==sport]
        future=[r for r in games if r["sport"]==sport]
        teams,x,y,dates=training_examples(past,now)
        base=fit_models(x,y)
        sx,sy,_,_=schedule_examples(past,now)
        sched=fit_models(sx,sy)
        adv=examples(past,now,evidence,boxes,future)
        train=[r for r in adv if r["actual"] is not None]
        targets={r["event_id"]:r for r in adv if r["actual"] is None}
        if len(train)>=40 and len({r["actual"] for r in train})>1:
            ax=np.asarray([r["x"] for r in train]); ay=np.asarray([r["actual"] for r in train])
            am=lr(ax,ay); ag=gb(ax,ay)
        else: am=ag=None
        for g in future:
            # Use actual generation timestamp, not a backdated or hypothetical lock.
            row=dict(sport=sport,event_id=str(g["event_id"]),home=g["home"],away=g["away"],
                     start_utc=g["date"].isoformat(),locked=bool(g.get("locked")),
                     existing=float(g["raw_home_probability"]),original_winner=g.get("predicted_winner"),
                     eligible_at_run=g["date"]>=now+pd.Timedelta(hours=1))
            oldf=legacy_features(teams,g,now)
            newf=live_features(hist,future,g,now)
            target=targets.get(str(g["event_id"]))
            if oldf is not None and base:
                row["same_data_legacy_equal"]=float(np.mean([m.predict_proba([oldf])[0,list(m.classes_).index(1)] for m in base.values()]))
            if newf is not None and sched:
                row["schedule_corrected_equal"]=float(np.mean([m.predict_proba([newf])[0,list(m.classes_).index(1)] for m in sched.values()]))
            if target is not None and am is not None:
                p=float(am.predict_proba([target["x"]])[0,1])
                q=float(ag.predict_proba([target["x"]])[0,1])
                row.update(advanced_lr=p,advanced_gb=q,advanced_elo=float(target["elo"]),
                           advanced_equal=(p+q+float(target["elo"]))/3)
            results.append(row)
    return dict(mode="DIAGNOSTIC_ONLY",generated_utc=now.isoformat(),snapshot_utc=generated.isoformat(),
                note="No calibration, stacking or Torch promotion; no bets or locked records changed.",rows=results)


if __name__=="__main__":
    h,conflicts=merged_history("backend_state/history.csv","audit_archive")
    snapshot=json.loads(Path("public/outcome_predictions.json").read_text())
    result=compare(snapshot,h,pd.Timestamp.now(tz="UTC"),context_load("backend_state/audit_context"),box_load("audit_archive"))
    result["archive_conflicts"]=conflicts
    print("AUDIT_LIVE_COMPARISON",json.dumps(result,allow_nan=False))
