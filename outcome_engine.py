"""Independent sports outcome research; no market input and no retraining.

The archived v1.6 raw models are not production-certified. Their outputs are
uncalibrated research forecasts, never a calibrated confidence or guarantee.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path
import warnings
import zipfile

import joblib
import numpy as np
import pandas as pd

FEATURES = ("hw", "aw", "hm", "am", "hd", "md", "hn", "an")
PRIMARY = {"NBA": "LR", "NFL": "RF", "NHL": "RF", "NCAAB": "RF", "NCAAF": "RF"}
MODE = "TRACK_ONLY"
VERSION = "v1.6_raw"


def utc(value):
    return pd.to_datetime(value, utc=True, errors="coerce")


def event_key(row):
    return str(row["sport"]), str(row["event_id"])


def valid_score(value):
    try:
        value = float(value)
        return math.isfinite(value) and value >= 0
    except (TypeError, ValueError):
        return False


def history_frame(records):
    d = pd.DataFrame(records).reindex(columns=[
        "sport", "event_id", "date", "home_id", "away_id",
        "home_score", "away_score", "home", "away",
    ])
    d["date"] = utc(d["date"])
    for c in ("home_score", "away_score"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    ok = d["date"].notna() & d["home_score"].map(valid_score) & d["away_score"].map(valid_score)
    return d.loc[ok].drop_duplicates(["sport", "event_id"], keep="last").sort_values("date")


def team_stats(history, sport, team, cutoff):
    d = history.loc[
        (history.sport == sport) & (history.date <= cutoff)
        & ((history.home_id.astype(str) == str(team)) | (history.away_id.astype(str) == str(team)))
    ]
    if d.empty:
        return 0.5, 0.0, 0
    home = d.home_id.astype(str) == str(team)
    scored = np.where(home, d.home_score, d.away_score)
    allowed = np.where(home, d.away_score, d.home_score)
    return float(np.mean(scored > allowed)), float(np.mean(scored - allowed)), len(d)


def load_archive(path):
    """Load only the existing, repository-owned model archive.

    Verify the declared bundle contract; never load files supplied by web visitors.
    The archive contains a reconstructed dataset, not a certified training manifest.
    Its latest timestamp provides a conservative lower bound on forecast availability.
    """
    path = Path(path)
    models = {}
    diagnostics = []
    if not path.is_file():
        return models, None, None, ["MODEL_ARCHIVE_MISSING"]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    try:
        with zipfile.ZipFile(path) as z:
            manifests = [n for n in z.namelist() if Path(n).name == "reconstructed.csv"]
            if len(manifests) != 1:
                return models, None, digest, ["MODEL_SOURCE_DATES_UNAVAILABLE"]
            src = pd.read_csv(z.open(manifests[0]), usecols=["time"])
            cutoff = utc(src["time"]).max()
            if pd.isna(cutoff):
                return models, None, digest, ["MODEL_SOURCE_DATES_UNAVAILABLE"]
            for n in z.namelist():
                stem = Path(n).stem
                if not n.endswith(".joblib") or stem not in {f"{s}_{a}" for s in PRIMARY for a in ("LR", "RF")}:
                    continue
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("error")
                        bundle = joblib.load(io.BytesIO(z.read(n)))
                    model = bundle["model"]
                    if tuple(bundle["features"]) != FEATURES or set(model.classes_) != {0, 1}:
                        raise ValueError("unexpected feature or class contract")
                    models[stem] = bundle
                except Exception as exc:
                    diagnostics.append(f"{stem}: {type(exc).__name__}")
            return models, cutoff, digest, diagnostics
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, pd.errors.ParserError) as exc:
        return {}, None, digest, [type(exc).__name__]


def forecast_games(upcoming, history, now, models, archive_cutoff, archive_sha):
    """Return all future matchups, with explicit unavailable states.

    Historical data is restricted to the legacy conservative 24-hour embargo.
    Missing data does not generate a default winner. Market data is never used.
    """
    now = utc(now)
    h = history_frame(history)
    cutoff = now - pd.Timedelta(hours=24)
    output = []
    for g in upcoming:
        start = utc(g.get("date", g.get("start_utc")))
        if pd.isna(start) or start <= now:
            continue
        sport, eid = event_key(g)
        algo = PRIMARY.get(sport)
        row = {
            "sport": sport, "event_id": eid, "home": g["home"], "away": g["away"],
            "home_id": str(g["home_id"]), "away_id": str(g["away_id"]),
            "start_utc": start.isoformat(), "prediction_utc": now.isoformat(),
            "model_version": VERSION, "model_sha256": archive_sha, "model": algo,
            "mode": MODE, "calibrated": False, "predicted_winner": None,
            "raw_home_probability": None, "raw_away_probability": None,
            "status": "UNAVAILABLE", "reason": None,
        }
        hw, hm, hn = team_stats(h, sport, g["home_id"], cutoff)
        aw, am, an = team_stats(h, sport, g["away_id"], cutoff)
        row["home_sample"] = hn
        row["away_sample"] = an
        row["home_win_pct"] = hw if hn else None
        row["away_win_pct"] = aw if an else None
        row["home_avg_margin"] = hm if hn else None
        row["away_avg_margin"] = am if an else None
        bundle = models.get(f"{sport}_{algo}")
        if bundle is None or archive_cutoff is None:
            row["reason"] = "MODEL_UNAVAILABLE"
        elif now <= utc(archive_cutoff) + pd.Timedelta(hours=24):
            row["reason"] = "MODEL_SOURCE_DATE_NOT_PAST"
        elif min(hn, an) < 3:
            row["reason"] = "INSUFFICIENT_TEAM_HISTORY"
        else:
            try:
                model = bundle["model"]
                values = (hw, aw, hm, am, hw-aw, hm-am, hn, an)
                x = pd.DataFrame([values], columns=FEATURES)
                p = float(model.predict_proba(x)[0, list(model.classes_).index(1)])
                if not math.isfinite(p) or not 0 <= p <= 1:
                    raise ValueError("invalid model output")
                row.update(
                    status="RESEARCH_FORECAST", raw_home_probability=p,
                    raw_away_probability=1-p, predicted_winner=row["home"] if p > 0.5 else row["away"] if p < 0.5 else None,
                    reason="MODEL_TIE" if p == 0.5 else None,
                )
            except Exception:
                row["reason"] = "MODEL_INFERENCE_FAILED"
        output.append(row)
    return sorted(output, key=lambda row: (row["start_utc"], row["sport"], row["event_id"]))


def first_pregame_forecasts(snapshots):
    """Immutable first available pregame forecast per event/archive/model."""
    eligible = []
    for r in snapshots:
        stamp, start = utc(r.get("prediction_utc")), utc(r.get("start_utc"))
        p = r.get("raw_home_probability")
        if (r.get("status") != "RESEARCH_FORECAST" or not r.get("predicted_winner") or
                pd.isna(stamp) or pd.isna(start) or stamp >= start or
                not valid_score(p) or float(p) > 1 or not r.get("model_sha256")):
            continue
        eligible.append((stamp, r))
    first = {}
    for _, r in sorted(eligible, key=lambda pair: pair[0]):
        key = (*event_key(r), utc(r["start_utc"]).isoformat(), r["model_version"], r["model_sha256"])
        first.setdefault(key, dict(r))
    return list(first.values())


def aligned_final(forecast, actual):
    """Return scores in frozen forecast orientation, never by row position alone."""
    def clean(value, *, name=False):
        if value is None or pd.isna(value):
            return ""
        value = str(value).strip()
        return value.casefold() if name else value
    fh, fa = (clean(forecast.get(k)) for k in ("home_id", "away_id"))
    ah, aa = (clean(actual.get(k)) for k in ("home_id", "away_id"))
    # Legacy forecasts omitted IDs; exact official display names can establish
    # orientation without guessing. Present IDs always take precedence.
    if not ah or not aa or ah == aa:
        return None
    if fh or fa:
        if not fh or not fa or fh == fa:
            return None
        left, right = (fh, fa), (ah, aa)
    else:
        left = tuple(clean(forecast.get(k), name=True) for k in ("home", "away"))
        right = tuple(clean(actual.get(k), name=True) for k in ("home", "away"))
        if not all(left + right) or left[0] == left[1]:
            return None
    h, a = float(actual["home_score"]), float(actual["away_score"])
    if left == right:
        return h, a, ah, aa
    if left == right[::-1]:
        return a, h, aa, ah
    return None


def record_final_dispute(row, actual, now, reason):
    """Append an observed discrepancy without changing frozen event or forecast identity."""
    def clean(value):
        return None if value is None or pd.isna(value) else str(value)
    evidence = {
        "reason": reason,
        "sport": str(actual["sport"]), "event_id": str(actual["event_id"]),
        "forecast_start_utc": utc(row["start_utc"]).isoformat(),
        "observed_final_start_utc": actual["date"].isoformat(),
        "observed_home_id": clean(actual.get("home_id")),
        "observed_away_id": clean(actual.get("away_id")),
        "observed_home_score": float(actual["home_score"]),
        "observed_away_score": float(actual["away_score"]),
    }
    chain = list(row.get("final_identity_disputes", []))
    if not any(all(old.get(k) == v for k, v in evidence.items()) for old in chain):
        chain.append(dict(evidence, observed_utc=now.isoformat()))
    row["final_identity_disputes"] = chain
    row["grading_reason"] = reason


def evaluate(snapshots, finals, now):
    """Grade only against observed final scores, with tie/pending kept separate."""
    now = utc(now)
    actuals = {event_key(r): r for r in history_frame(finals).to_dict("records")}
    results = []
    for r in first_pregame_forecasts(snapshots):
        row = dict(r, result="PENDING", actual_winner=None, final_home_score=None,
                   final_away_score=None, brier=None, final_identity_verified=False,
                   final_home_id=None, final_away_id=None, final_start_utc=None, grading_reason=None)
        if r.get("result") in ("CORRECT","INCORRECT","TIE"):
            row.setdefault("previous_grade", {k:r.get(k) for k in ("result","actual_winner","final_home_score","final_away_score","brier","final_identity_verified","final_start_utc")})
        actual = actuals.get(event_key(r))
        if actual is not None and utc(r["start_utc"]) < now and actual["date"] < now:
            if utc(r["start_utc"]) != actual["date"]:
                record_final_dispute(row, actual, now, "FINAL_SCHEDULE_IDENTITY_UNVERIFIED")
                results.append(row)
                continue
            aligned = aligned_final(r, actual)
            if aligned is None:
                record_final_dispute(row, actual, now, "FINAL_TEAM_IDENTITY_UNVERIFIED")
                results.append(row)
                continue
            h, a, hid, aid = aligned
            row.update(final_home_score=h, final_away_score=a, final_identity_verified=True,
                       final_home_id=hid, final_away_id=aid, final_start_utc=actual["date"].isoformat())
            if h == a:
                row["result"] = "TIE"
            else:
                home_won = h > a
                winning_team = r["home"] if home_won else r["away"]
                row.update(actual_winner=winning_team,
                           result="CORRECT" if r["predicted_winner"] == winning_team else "INCORRECT",
                           brier=(float(r["raw_home_probability"]) - int(home_won))**2)
        results.append(row)
    return results


def summarize(results):
    def stats(rows):
        graded = [r for r in rows if r["result"] in ("CORRECT", "INCORRECT")]
        correct = sum(r["result"] == "CORRECT" for r in graded)
        return {"graded_count": len(graded), "correct": correct,
                "incorrect": len(graded)-correct,
                "pending": sum(r["result"] == "PENDING" for r in rows),
                "ties": sum(r["result"] == "TIE" for r in rows),
                "accuracy": correct/len(graded) if graded else None,
                "brier": sum(r["brier"] for r in graded)/len(graded) if graded else None}
    return {"overall": stats(results), "by_sport": {
        sport: stats([r for r in results if r["sport"] == sport]) for sport in PRIMARY
    }}


def publish_outcomes(upcoming, history, now, archive, destination, intelligence=None, forecast_transform=None):
    """Publish an isolated research snapshot and durable first-forecast ledger.

    Prior generated public results retain their original forecast timestamps even
    after a CI cache miss. A previously observed final is retained if its history
    entry is missing this run; a fresh official result can correct the grade.
    """
    destination = Path(destination)
    previous = {}
    if destination.exists():
        # Fail loudly on damaged history instead of silently replacing the ledger.
        previous = json.loads(destination.read_text())
        if not isinstance(previous.get("results"), list):
            raise ValueError("invalid prior outcome ledger")
    models, training_floor, digest, diagnostics = load_archive(archive)
    predictions = forecast_games(upcoming, history, now, models, training_floor, digest)
    if forecast_transform is not None:
        predictions = forecast_transform(predictions)
    prior = previous.get("results", [])
    known = {event_key(r): r for r in history_frame(history).to_dict("records")}
    for r in prior:
        if (event_key(r) not in known and r.get("result") in ("CORRECT", "INCORRECT", "TIE")
                and r.get("final_identity_verified") is True
                and r.get("final_home_id") and r.get("final_away_id")
                and r.get("final_start_utc") and utc(r["final_start_utc"]) == utc(r["start_utc"])
                and valid_score(r.get("final_home_score")) and valid_score(r.get("final_away_score"))):
            known[event_key(r)] = {"sport": r["sport"], "event_id": r["event_id"],
                                   "date": r["final_start_utc"], "home": r["home"], "away": r["away"],
                                   "home_id": r["final_home_id"], "away_id": r["final_away_id"],
                                   "home_score": r["final_home_score"], "away_score": r["final_away_score"]}
    results = evaluate(prior+predictions, list(known.values()), now)
    payload = {
        "project": "OmniQuant", "mode": MODE, "scope": "TEAM_OUTCOME_RESEARCH",
        "generated_utc": utc(now).isoformat(), "model_version": VERSION,
        "model_sha256": digest, "model_source_latest_utc": training_floor.isoformat() if training_floor is not None else None,
        "production_certified": False, "calibrated": False,
        "validation_note": "Archived raw model; source completion timestamps and original training reproducibility are not certified. Conservative 24-hour history embargo.",
        "model_count": len(models), "model_diagnostics": diagnostics,
        "prediction_count": len(predictions), "predictions": predictions,
        "results": results, "performance": summarize(results),
    }
    from pick_locks import apply_locks
    from datetime import datetime, timezone
    apply_locks(previous, payload, datetime.now(timezone.utc))
    payload["locked_performance"] = summarize(payload["locked_results"])
    payload["prediction_count"] = sum(r["status"] == "RESEARCH_FORECAST" for r in predictions)
    versions=sorted({r["model_version"] for r in predictions if r["status"]=="RESEARCH_FORECAST"})
    if any(v!=VERSION for v in versions):
        payload["active_model_versions"]=versions
        payload["model_version"]="mixed_outcome_research" if len(versions)>1 else versions[0]
        payload["validation_note"]="Reviewed v4 research routing where eligible, incumbent fallback elsewhere; row-level model version and artifact hash identify each forecast. Raw uncalibrated outputs."
    # Preserve the original challenger snapshot and ledger on a failed research run.
    if intelligence is not None or "intelligence" in previous:
        payload["intelligence"] = intelligence if intelligence is not None else previous["intelligence"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, allow_nan=False))
    tmp.replace(destination)
    return payload
