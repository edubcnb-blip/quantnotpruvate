"""Score recorded pregame full-game total forecasts against observed finals.

No prices, EV or network calls. An O/U result is scored only when a real
previously recorded line and directional forecast exist. Points/goals error
can be scored without any market line.
"""
from totals_engine import number, timestamp, event_start_key, matching_event, identity_value
from statistics import mean

def key(r):
    return (*event_start_key(r),str(r.get("model_version","totals_baseline_v1")))

def same_game(row, final):
    """Strict event and team match, allowing tip-off to move by up to an hour."""
    start = timestamp(row.get("start_utc"))
    actual = timestamp(final.get("start_utc") or final.get("date"))
    stamp = timestamp(row.get("prediction_utc"))
    if start is None or actual is None or abs((actual-start).total_seconds()) > 3600:
        return False
    if start != actual and (stamp is None or stamp >= actual):
        return False
    return matching_event(row, dict(final, start_utc=row["start_utc"]), allow_reversed=True)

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
        row=ledger.setdefault(k,dict(sport=r["sport"],event_id=str(r["event_id"]),model_version=k[3],
            home=r["home"],away=r["away"],home_id=identity_value(r.get("home_id")) or None,away_id=identity_value(r.get("away_id")) or None,prediction_utc=stamp.isoformat(),start_utc=start.isoformat(),
            projected_total=estimate,actual_total=None,error=None,absolute_error=None,
            line=None,selection=None,line_prediction_utc=None,line_projected_total=None,
            ou_result="PENDING",final=False))
        # An O/U call can arrive after the first standalone score projection.
        line=number(r.get("line"))
        if matching_event(row,r) and row.get("selection") is None and r.get("selection") in ("OVER","UNDER") and line is not None and line>0:
            row.update(selection=r["selection"],line=line,line_prediction_utc=stamp.isoformat(),line_projected_total=estimate,line_updated_utc=identity_value(r.get("line_updated_utc")) or None,line_source=identity_value(r.get("line_source")) or None,bookmaker=identity_value(r.get("bookmaker")) or None)
    actuals={}
    for g in history:
        date=timestamp(g.get("date"))
        if date is None or date>=now:
            continue
        h,a=number(g.get("home_score")),number(g.get("away_score"))
        if h is not None and a is not None:
            actuals.setdefault((str(g["sport"]),str(g["event_id"])),[]).append((g,h+a))
    for row in ledger.values():
        candidates=actuals.get((row["sport"],row["event_id"]),[])
        verified=[(g,t) for g,t in candidates if same_game(row,g)]
        if verified and len({t for _,t in verified})==1:
            actual=verified[-1][1]
            row.update(final_identity_verified=True,final_start_utc=event_start_key(verified[-1][0])[2],grading_reason=None)
        elif candidates:
            # Keep the frozen call and old grade for audit, but exclude the
            # disputed settlement from current performance.
            if row.get("final"):
                row.setdefault("previous_grade",{k:row.get(k) for k in ("actual_total","error","absolute_error","ou_result")})
            row.update(final=False,actual_total=None,error=None,absolute_error=None,ou_result="PENDING",
                       final_identity_verified=False,grading_reason="FINAL_IDENTITY_UNVERIFIED")
            continue
        elif row.get("final") and row.get("final_identity_verified") is True and row.get("final_start_utc")==event_start_key(row)[2]:
            actual=number(row.get("actual_total"))
        else:
            if row.get("final"):
                row.setdefault("previous_grade",{k:row.get(k) for k in ("actual_total","error","absolute_error","ou_result")})
                row.update(final=False,actual_total=None,error=None,absolute_error=None,ou_result="PENDING",
                           final_identity_verified=False,grading_reason="LEGACY_FINAL_UNVERIFIED")
            actual=None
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
            actuals[str(g["sport"]),str(g["event_id"])]=(g,h,a)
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
        unique=group,*event_start_key(r)
        if unique in seen:
            continue
        seen.add(unique)
        metrics=out.setdefault(group,dict(wins=0,losses=0,ties=0,no_call=0,pending=0))
        final=actuals.get((sport,event))
        if final is None or not matching_event(r,final[0]):
            metrics["pending"]+=1
        elif final[1]==final[2]: metrics["ties"]+=1
        elif p==.5: metrics["no_call"]+=1
        else: metrics["wins" if (p>.5)==(final[1]>final[2]) else "losses"]+=1
    for metrics in out.values():
        n=metrics["wins"]+metrics["losses"]
        metrics["accuracy"]=metrics["wins"]/n if n else None
    return out
