"""Score recorded pregame full-game total forecasts against observed finals.

No prices, EV or network calls. An O/U result is scored only when a real
previously recorded line and directional forecast exist. Points/goals error
can be scored without any market line.
"""
from totals_engine import number, timestamp
from statistics import mean

def key(r):
    return (str(r["sport"]),str(r["event_id"]),str(r.get("model_version","totals_baseline_v1")))

def compare_totals(predictions, history, now, prior=()):
    ledger={key(r):dict(r) for r in prior}
    eligible=[]
    for r in predictions:
        stamp,start=timestamp(r.get("prediction_utc")),timestamp(r.get("start_utc"))
        estimate=number(r.get("projected_total"))
        if r.get("market")!="totals" or stamp is None or start is None or not stamp<start or stamp>now or estimate is None:
            continue
        eligible.append((stamp,r,estimate,start))
    for stamp,r,estimate,start in sorted(eligible,key=lambda item:item[0]):
        k=key(r)
        row=ledger.setdefault(k,dict(sport=r["sport"],event_id=str(r["event_id"]),model_version=k[2],
            home=r["home"],away=r["away"],prediction_utc=stamp.isoformat(),start_utc=start.isoformat(),
            projected_total=estimate,actual_total=None,error=None,absolute_error=None,
            line=None,selection=None,line_prediction_utc=None,line_projected_total=None,
            ou_result="PENDING",final=False))
        # An O/U call can arrive after the first standalone score projection.
        line=number(r.get("line"))
        if row.get("selection") is None and r.get("selection") in ("OVER","UNDER") and line is not None and line>0:
            row.update(selection=r["selection"],line=line,line_prediction_utc=stamp.isoformat(),line_projected_total=estimate)
    actuals={}
    for g in history:
        date=timestamp(g.get("date"))
        if date is None or date>=now:
            continue
        h,a=number(g.get("home_score")),number(g.get("away_score"))
        if h is not None and a is not None:
            actuals[str(g["sport"]),str(g["event_id"])]=h+a
    for row in ledger.values():
        actual=actuals.get((row["sport"],row["event_id"]))
        if actual is None:
            actual=number(row.get("actual_total")) if row.get("final") else None
        if actual is None:
            continue
        error=round(actual-row["projected_total"],2)
        result="NO_CALL"
        if row.get("selection") in ("OVER","UNDER") and row.get("line") is not None:
            line=row["line"]
            result="PUSH" if actual==line else "WIN" if (actual>line)==(row["selection"]=="OVER") else "LOSS"
        row.update(final=True,actual_total=actual,error=error,absolute_error=abs(error),ou_result=result)
    return sorted(ledger.values(),key=lambda r:r["start_utc"],reverse=True)

def summarize_totals(rows):
    final=[r for r in rows if r["final"]]
    wins=sum(r["ou_result"]=="WIN" for r in final)
    losses=sum(r["ou_result"]=="LOSS" for r in final)
    return {"projected_games":len(rows),"final_games":len(final),"pending":len(rows)-len(final),
            "wins":wins,"losses":losses,"pushes":sum(r["ou_result"]=="PUSH" for r in final),
            "no_call":sum(r["ou_result"]=="NO_CALL" for r in final),
            "hit_rate":wins/(wins+losses) if wins+losses else None,
            "mean_absolute_error":mean(r["absolute_error"] for r in final) if final else None}

def summarize_winners(predictions, history, now, since=None):
    actuals={}
    for g in history:
        stamp=timestamp(g.get("date"))
        h,a=number(g.get("home_score")),number(g.get("away_score"))
        if stamp is not None and stamp<now and h is not None and a is not None:
            actuals[str(g["sport"]),str(g["event_id"])]=(h,a)
    eligible=[]
    for r in predictions:
        stamp,start=timestamp(r.get("prediction_utc")),timestamp(r.get("start_utc"))
        p=number(r.get("raw_home_probability"))
        if stamp is not None and start is not None and stamp<start and stamp<=now and p is not None and p<=1 and (since is None or start>=since):
            eligible.append((stamp,r,p))
    out={}
    seen=set()
    for _,r,p in sorted(eligible,key=lambda x:x[0]):
        sport,event=str(r["sport"]),str(r["event_id"])
        group="/".join((sport,str(r.get("version")),str(r.get("model"))))
        unique=group,event
        if unique in seen:
            continue
        seen.add(unique)
        metrics=out.setdefault(group,dict(wins=0,losses=0,ties=0,no_call=0,pending=0))
        final=actuals.get((sport,event))
        if final is None: metrics["pending"]+=1
        elif final[0]==final[1]: metrics["ties"]+=1
        elif p==.5: metrics["no_call"]+=1
        else: metrics["wins" if (p>.5)==(final[0]>final[1]) else "losses"]+=1
    for metrics in out.values():
        n=metrics["wins"]+metrics["losses"]
        metrics["accuracy"]=metrics["wins"]/n if n else None
    return out
