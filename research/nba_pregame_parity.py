"""Read-only comparison of dated NBA schedule inputs to published research.
No training, network requests, odds invention, event deletion or ledger writes.
Caller supplies actual timestamped ESPN NBA scoreboard JSON and immutable exports.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path

def utc(s):
    if not isinstance(s, str):
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d.astimezone(timezone.utc) if d.tzinfo else None
    except ValueError:
        return None

def read(path):
    return json.loads(Path(path).read_text())

def key_for(row):
    return str(row.get("event_id") or row.get("id") or "")

def record_key(row):
    teams = row.get("teams") or {}
    ids = tuple(str(row.get(f"{side}_id") or (teams.get(side) or {}).get("id") or "") for side in ("home","away"))
    return key_for(row), utc(row.get("start_utc") or row.get("start") or row.get("date")), *ids

def eligible(row, now):
    return row.get("sport") == "NBA" and record_key(row)[1] is not None and record_key(row)[1] > now

def parse_schedule(payloads, now):
    """Deduplicate exact events, quarantine conflicting ID/schedule/orientation."""
    observed, conflicts, invalid = {}, set(), 0
    for payload in payloads:
        if not isinstance(payload.get("events"), list):
            raise ValueError("Invalid ESPN scoreboard response")
        for e in payload["events"]:
            try:
                status = e["status"]["type"]
                if status.get("state") != "pre" or status.get("completed"):
                    continue
                comp = e["competitions"][0]
                teams = {t["homeAway"]:t["team"] for t in comp["competitors"]}
                start = utc(e["date"])
                if (not start or not e.get("id") or len(comp["competitors"])!=2
                    or set(teams)!={"home","away"} or str(comp.get("id"))!=str(e["id"])
                    or utc(comp.get("date"))!=start or comp.get("status",{}).get("type",{}).get("state")!="pre"):
                    raise ValueError("unverified fixture identity")
                if start <= now:
                    continue
                row = dict(sport="NBA", event_id=str(e["id"]), start_utc=start.isoformat(),
                           home_id=str(teams["home"]["id"]), away_id=str(teams["away"]["id"]),
                           home=teams["home"]["displayName"],away=teams["away"]["displayName"])
                if not row["home_id"] or not row["away_id"] or row["home_id"]==row["away_id"]:
                    raise ValueError("invalid teams")
                eid=row["event_id"]
                if eid in observed and record_key(observed[eid])!=record_key(row):
                    conflicts.add(eid)
                else:
                    observed[eid]=row
            except (KeyError,ValueError,IndexError,TypeError):
                invalid+=1
    return {k:v for k,v in observed.items() if k not in conflicts}, sorted(conflicts), invalid

def winner_valid(r, now):
    a,b = r.get("raw_home_probability"),r.get("raw_away_probability")
    observed,pregame = utc(r.get("prediction_utc")),record_key(r)[1]
    return (r.get("status")=="RESEARCH_FORECAST" and observed is not None and pregame is not None
            and observed <= now < pregame and observed < pregame
            and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in (a,b))
            and abs(a+b-1)<1e-6 and ((a>.5 and r.get("predicted_winner")==r.get("home"))
            or (b>.5 and r.get("predicted_winner")==r.get("away"))))

def audit(payloads, outcomes, expanded, sports, totals, now):
    schedule, conflicts, invalid = parse_schedule(payloads,now)
    def by_id(rows):
        b=defaultdict(list)
        for r in rows:
            if r.get("sport")=="NBA": b[key_for(r)].append(r)
        return b
    fo, ex, sp, to = [by_id(rows) for rows in (outcomes.get("predictions",[]),expanded.get("games",[]),sports.get("games",[]),totals.get("predictions",[]))]
    def matching(rows,row):
        return [r for r in rows.get(key_for(row),[]) if record_key(r)==record_key(row)]
    rows=[]
    metrics=Counter()
    for eid,g in sorted(schedule.items(),key=lambda kv:record_key(kv[1])[1]):
        forecast, stats, rich = matching(fo,g),matching(ex,g),matching(sp,g)
        markets=matching(to,g)
        usable=len(forecast)==1 and winner_valid(forecast[0],now)
        reason=("PREDICTED" if usable else "IDENTITY_OR_DUPLICATE_REVIEW" if fo.get(eid) and len(forecast)!=1
                else ("MODEL_UNAVAILABLE_"+str(forecast[0].get("reason") or "INVALID_OUTPUT")) if forecast else "MISSING_FORECAST")
        model_stats=len(stats)==1
        has_form=model_stats and all(isinstance(stats[0].get(side+"_stats",{}).get("last_5_win_pct"),(int,float))
                 and isinstance(stats[0].get(side+"_stats",{}).get("last_10_win_pct"),(int,float)) for side in ("home","away"))
        metrics["schedule_games"]+=1;metrics["valid_winner_forecasts"]+=int(usable)
        metrics["published_stats_exact_match"]+=int(model_stats);metrics["recent_form_both_teams"]+=int(has_form)
        metrics["rich_sports_feed_exact_match"]+=int(len(rich)==1)
        for k in ("totals","totals_h1","totals_h2"):
            m=[r for r in markets if r.get("market")==k]
            if len(m)==1:
                metrics[k+"_projected"]+=int(m[0].get("projected_total") is not None)
                metrics[k+"_line_available"]+=int(m[0].get("line") is not None)
                metrics[k+"_price_available"]+=int(m[0].get("decimal_odds") is not None)
        rows.append({**g,"status":reason,"winner":forecast[0].get("predicted_winner") if usable else None,
                     "historical_team_stats":model_stats,"recent_form":has_form,"richer_feed":len(rich)==1})
    return {"as_of":now.isoformat(),"scope":"NBA ESPN three-day source parity only; independent NBA CDN not established",
            "counts":dict(metrics),"conflicting_schedule_ids":conflicts,"invalid_schedule_rows":invalid,
            "unmatched_forecast_ids":sorted(set(eid for eid,v in fo.items() if any(eligible(r,now) for r in v))-set(schedule)),
            "games":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scoreboard",action="append",required=True)
    for arg in ("outcomes","expanded","sports","totals","as-of","output"):p.add_argument("--"+arg,required=True)
    args=p.parse_args();now=utc(args.as_of)
    if now is None:p.error("as-of must be timezone-aware")
    result=audit([read(s) for s in args.scoreboard],*(read(x) for x in (args.outcomes,args.expanded,args.sports,args.totals)),now)
    Path(args.output).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["counts"],sort_keys=True))
if __name__=="__main__":main()
