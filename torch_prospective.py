"""Nightly prospective Torch comparison; no market requests or live pick changes."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from outcome_engine import history_frame, utc
from audit_metrics import log_losses
from shadow_research import (SPORTS, EMBARGO, training_examples, features,
                             fit_models, load_weights)
from torch_challenger import fit, fit_regularized, predict

VERSION = "torch_prospective_v1"
MODELS = ("ADAPTIVE", "TORCH_MLP", "TORCH_REGULARIZED", "ADAPTIVE_TORCH_REG_20")


def upcoming_games(snapshot, now):
    stamp = utc(snapshot.get("updated_utc"))
    if pd.isna(stamp) or stamp > now or now-stamp > pd.Timedelta(hours=12):
        return [], "STALE_OR_INVALID_SNAPSHOT"
    games = []
    for g in snapshot.get("games", []):
        if g.get("sport") not in SPORTS or str(g.get("status", "")).lower() not in ("scheduled", "status_scheduled", "pre-game"):
            continue
        observed = utc(g.get("schedule_observed_utc", snapshot.get("updated_utc")))
        if pd.isna(observed) or observed > now or now-observed > pd.Timedelta(hours=12):
            continue
        start = utc(g.get("start"))
        if pd.isna(start) or not now+pd.Timedelta(hours=1) <= start <= now+pd.Timedelta(hours=48):
            continue
        teams = g.get("teams") or {}
        home, away = teams.get("home") or {}, teams.get("away") or {}
        if not g.get("id") or not home.get("id") or not away.get("id") or home["id"] == away["id"]:
            continue
        games.append(dict(sport=g["sport"], event_id=str(g["id"]), start=start,
                          home_id=str(home["id"]), away_id=str(away["id"]),
                          schedule_observed_utc=observed.isoformat(),
                          schedule_source=g.get("schedule_source","DASHBOARD_CACHE")))
    return games, "OK"


def summarize(ledger):
    output = {}
    for sport in SPORTS:
        relevant = [r for r in ledger if r["sport"] == sport]
        graded = [r for r in relevant if r["status"] == "GRADED"]
        metrics = {}
        for name in MODELS:
            p = np.asarray([r["probabilities"][name] for r in graded])
            y = np.asarray([r["actual_home_win"] for r in graded])
            picks = p != .5
            metrics[name] = dict(
                samples=len(graded),
                brier=float(np.mean((p-y)**2)) if len(y) else None,
                log_loss=float(np.mean(log_losses(y,p))) if len(y) else None,
                accuracy=float(np.mean((p[picks]>.5)==y[picks])) if picks.any() else None,
                no_call=int((~picks).sum()))
        output[sport] = dict(recorded=len(relevant), graded=len(graded),
                             pending=sum(r["status"]=="PENDING" for r in relevant),
                             ties=sum(r["status"]=="TIE" for r in relevant),
                             schedule_mismatch=sum(r["status"]=="MISMATCH" for r in relevant),
                             metrics=metrics, milestones=[n for n in (30,60,100,150) if len(graded)>=n])
    return output


def grade_existing(history, prior, now):
    """Grade from final-only backend history, never from a live scoreboard."""
    now = utc(now)
    if not isinstance(prior, list):
        raise ValueError("Invalid prospective ledger")
    existing = {}
    for row in prior:
        if row["version"] != VERSION or tuple(sorted(row["probabilities"])) != tuple(sorted(MODELS)):
            raise ValueError("Incompatible prospective ledger schema")
        key = row["sport"],row["event_id"]
        if key in existing:
            raise ValueError("Duplicate prospective ledger entry")
        existing[key] = dict(row)
    h = history_frame(history)
    finals = {(r["sport"], str(r["event_id"])):r for r in h.to_dict("records")}
    # Backend history is populated only when the source marks a game completed.
    # The 24h embargo remains in training, not grading confirmed finals.
    for key,row in existing.items():
        final = finals.get(key)
        if row["status"] != "PENDING" or final is None or final["date"] >= now:
            continue
        if (str(final["home_id"]) != row["home_id"] or str(final["away_id"]) != row["away_id"]
                or abs(final["date"]-utc(row["start_utc"])) > pd.Timedelta(minutes=60)):
            row.update(status="MISMATCH", reviewed_utc=now.isoformat())
            continue
        if not utc(row["prediction_utc"]) < final["date"]:
            row.update(status="MISMATCH", reviewed_utc=now.isoformat())
            continue
        if final["home_score"] == final["away_score"]:
            row.update(status="TIE", graded_utc=now.isoformat(), grade_source="BACKEND_CONFIRMED_FINAL")
        else:
            row.update(status="GRADED", actual_home_win=int(final["home_score"]>final["away_score"]),
                       graded_utc=now.isoformat(), grade_source="BACKEND_CONFIRMED_FINAL", final_home_score=float(final["home_score"]),
                       final_away_score=float(final["away_score"]))
    return existing, h, finals


def grade_report(history, prior, now):
    """No fitting, schedule lookups, or new forecast generation."""
    now=utc(now)
    existing, _, _ = grade_existing(history,prior,now)
    ledger=list(existing.values())
    before=sum(r["status"] == "GRADED" for r in prior)
    sports=summarize(ledger)
    for sport,d in sports.items():
        d["past_start_pending"]=sum(r["sport"]==sport and r["status"]=="PENDING"
                                    and utc(r["start_utc"])<now for r in ledger)
    return ledger, dict(version=VERSION, mode="TRACK_ONLY", scope="GRADE_ONLY",
                        generated_utc=now.isoformat(), new_forecasts=0,
                        newly_graded=sum(r["status"]=="GRADED" for r in ledger)-before,
                        provider_requests=0, sports=sports)


def run(snapshot, history, prior, now, weights_path, clock=None):
    now=utc(now)
    existing,h,finals=grade_existing(history,prior,now)
    upcoming, snapshot_status = upcoming_games(snapshot, now)
    added, unavailable = 0, 0
    for sport in SPORTS:
        future = [g for g in upcoming if g["sport"]==sport and (sport,g["event_id"]) not in existing
                  and (sport,g["event_id"]) not in finals]
        if not future:
            continue
        past = h[h.sport == sport].to_dict("records")
        teams,x,y,dates = training_examples(past,now)
        baseline = fit_models(x,y)
        raw = fit(x,y)
        reg = fit_regularized(x,y,dates)
        if not baseline or raw is None or reg is None:
            unavailable += len(future)
            continue
        model, audit = reg
        weights = load_weights(weights_path,sport,now)
        for g in future:
            stamp = utc(clock()) if clock else now
            if pd.isna(stamp) or stamp < now or g["start"] < stamp+pd.Timedelta(hours=1):
                unavailable += 1
                continue
            f = features(teams,g,now)
            if f is None:
                unavailable += 1
                continue
            base = sum(weights[k]*float(m.predict_proba([f])[0,list(m.classes_).index(1)])
                       for k,m in baseline.items())
            original = float(predict(raw,[f])[0])
            regularized = float(predict(model,[f])[0])
            ps = dict(zip(MODELS, (base,original,regularized,.8*base+.2*regularized)))
            if not all(np.isfinite(p) and 0<=p<=1 for p in ps.values()):
                raise ValueError("Non-finite prospective prediction")
            key = sport,g["event_id"]
            existing[key] = dict(version=VERSION, sport=sport, event_id=g["event_id"],
                                 home_id=g["home_id"], away_id=g["away_id"],
                                 start_utc=g["start"].isoformat(), prediction_utc=stamp.isoformat(),
                                 features_as_of=now.isoformat(), snapshot_utc=g["schedule_observed_utc"],
                                 schedule_source=g["schedule_source"],
                                 mode="TRACK_ONLY", status="PENDING", probabilities=ps,
                                 baseline_weights=weights, training_games=len(y), regularized_audit=audit)
            added += 1
    ledger = list(existing.values())
    return ledger, dict(version=VERSION, mode="TRACK_ONLY", generated_utc=now.isoformat(),
                        snapshot_status=snapshot_status, new_forecasts=added, unavailable=unavailable,
                        provider_requests=snapshot.get("schedule_requests",0),
                        schedule_health=snapshot.get("schedule_health",{}), sports=summarize(ledger))


def atomic_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, allow_nan=False))
    tmp.replace(path)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--history", default="backend_state/history.csv")
    p.add_argument("--snapshot", default="data/sports.json")
    p.add_argument("--directory", default="torch_prospective_state")
    p.add_argument("--refresh-schedule",action="store_true",help="Refresh free dated ESPN schedules only")
    p.add_argument("--grade-only",action="store_true",help="Grade confirmed finals without fitting or schedule requests")
    args=p.parse_args()
    if args.grade_only and args.refresh_schedule:
        p.error("Grade-only cannot refresh schedules")
    directory=Path(args.directory)
    ledger_path=directory/"ledger.json"
    restored=ledger_path.exists()
    if args.grade_only and not restored:
        raise SystemExit("Missing prospective ledger; refusing to reset it during grading")
    prior=json.loads(ledger_path.read_text()) if restored else []
    history=pd.read_csv(args.history,dtype={"home_id":str,"away_id":str,"event_id":str}).to_dict("records")
    if args.grade_only:
        ledger,report=grade_report(history,prior,pd.Timestamp.now(tz="UTC"))
        report["ledger_restored"]=True
        atomic_json(ledger_path,ledger)
        atomic_json(directory/"summary.json",report)
        print("TORCH_PROSPECTIVE",json.dumps(report,allow_nan=False))
        return
    snapshot=json.loads(Path(args.snapshot).read_text())
    if args.refresh_schedule:
        from torch_schedule import refresh
        snapshot=refresh(snapshot,pd.Timestamp.now(tz="UTC"))
    ledger,report=run(snapshot,history,prior,pd.Timestamp.now(tz="UTC"),
                      Path("overnight_state/backtest.json"),clock=lambda:pd.Timestamp.now(tz="UTC"))
    report["ledger_restored"]=restored
    atomic_json(ledger_path,ledger)
    atomic_json(directory/"summary.json",report)
    print("TORCH_PROSPECTIVE",json.dumps(report,allow_nan=False))


if __name__=="__main__":
    main()
