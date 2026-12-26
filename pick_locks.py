"""One durable selection per scheduled matchup. No retrospective locks."""
from datetime import datetime, timedelta, timezone
from math import isfinite

LOCK_LEAD_MINUTES = 60
EARLY_SEAL_MINUTES = 15
MAX_SEAL_CANDIDATE_AGE = timedelta(minutes=30)

def stamp(value):
    t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("Timezone required")
    return t.astimezone(timezone.utc)


def key(r):
    return f"{r['sport']}/{r['event_id']}/{stamp(r['start_utc']).isoformat()}"


def eligible(r, now):
    if r.get("status") != "RESEARCH_FORECAST":
        return False
    try:
        p, q = r["raw_home_probability"], r["raw_away_probability"]
        return (isfinite(p) and isfinite(q) and min(p,q) >= 0 and abs(p+q-1)<1e-6
                and p != q and r["home"] != r["away"] and r.get("model_sha256")
                and r["predicted_winner"] == (r["home"] if p > q else r["away"])
                and stamp(r["prediction_utc"]) <= now)
    except (KeyError, ValueError, TypeError):
        return False


def apply_locks(previous, payload, observed, *, record_candidates=True):
    now = stamp(observed)
    ledger = {k: dict(v) for k, v in previous.get("pick_ledger", {}).items()}
    if previous.get("lock_policy") and "pick_ledger" not in previous:
        raise ValueError("Missing pick history")
    # Preserve confirmed historical locks. Migrate only genuine pre-cutoff candidates.
    for k, entry in list(ledger.items()):
        if not entry.get("locked"):
            cutoff = stamp(entry["start_utc"]) - timedelta(minutes=LOCK_LEAD_MINUTES)
            if stamp(entry["observed_utc"]) > cutoff or not eligible(entry, cutoff):
                del ledger[k]
            else:
                entry["cutoff_utc"] = cutoff.isoformat()
    original = {}
    for r in sorted(payload["results"], key=lambda r: stamp(r["prediction_utc"])):
        original.setdefault(key(r), r)
    for i, r in enumerate(payload["predictions"]):
        k = key(r)
        start = stamp(r["start_utc"])
        cutoff = start - timedelta(minutes=LOCK_LEAD_MINUTES)
        old = ledger.get(k)
        if old and (old["home"],old["away"]) != (r["home"],r["away"]):
            raise ValueError("Matchup changed for same event and time")
        if (record_candidates and now <= cutoff and eligible(r, now) and
                (not old or (not old.get("locked") and stamp(old["prediction_utc"]) < stamp(r["prediction_utc"])))):
            changes = list(old["changes"]) if old else []
            prior = old or original.get(k)
            if prior and prior["predicted_winner"] != r["predicted_winner"]:
                changes.append(dict(before=prior["predicted_winner"], after=r["predicted_winner"],
                                    at=r["prediction_utc"], before_home=prior["raw_home_probability"],
                                    after_home=r["raw_home_probability"], reason="Model revision changed" if
                                    prior["model_sha256"] != r["model_sha256"] else "Home probability crossed 50%"))
            ledger[k] = dict(r, changes=changes, observed_utc=now.isoformat(),
                             cutoff_utc=cutoff.isoformat(), locked=False)
        if k in ledger:
            payload["predictions"][i] = ledger[k]
        elif now >= cutoff:
            payload["predictions"][i] = dict(r,status="NO_LOCK",predicted_winner=None,reason="NO_LOCK")
    locked = []
    # Preserve the prior grade audit when an official schedule change disputes settlement.
    prior_locked = {key(r): r for r in previous.get("locked_results", [])}
    for k, entry in ledger.items():
        cutoff = stamp(entry["cutoff_utc"])
        # The pre-collection job sees only already persisted candidates. Seal a
        # recent one in the final scheduling interval BEFORE the deadline,
        # rather than requiring a worker to arrive at the exact second.
        # A seal is not proof of when GitHub accepted or the dashboard served it.
        early_seal = (not record_candidates and not entry["locked"] and
                      cutoff - timedelta(minutes=EARLY_SEAL_MINUTES) <= now < cutoff and
                      timedelta(0) <= now - stamp(entry["observed_utc"]) <= MAX_SEAL_CANDIDATE_AGE and
                      eligible(entry, now))
        if entry["locked"] or now >= cutoff or early_seal:
            if not entry["locked"]:
                entry["lock_confirmed_utc"] = now.isoformat()
                entry["effective_cutoff_utc"] = entry["cutoff_utc"]
                entry["precutoff_observation_verified"] = stamp(entry["observed_utc"]) <= stamp(entry["cutoff_utc"]) and eligible(entry,stamp(entry["observed_utc"]))
                entry["lock_confirmation_status"] = ("ON_TIME" if now <= cutoff else "LATE")
                entry["seal_reason"] = "PRE_CUTOFF_PERSISTED_CANDIDATE" if early_seal else "CUTOFF_FINALIZATION"
                entry["confirmation_delay_seconds"] = (now - cutoff).total_seconds()
                entry["publication_verified"] = False  # verified separately against durable commit metadata
            entry["locked"] = True
            final = original.get(k, {})
            grade = dict(entry, result="PENDING", actual_winner=None, brier=None,
                         final_home_score=None,final_away_score=None)
            old_grade = prior_locked.get(k, {})
            for field in ("previous_grade", "final_identity_disputes"):
                if field in old_grade:
                    grade[field] = old_grade[field]
            if final.get("final_identity_disputes"):
                chain = list(grade.get("final_identity_disputes", []))
                for evidence in final["final_identity_disputes"]:
                    if evidence not in chain:
                        chain.append(evidence)
                grade["final_identity_disputes"] = chain
            if final.get("grading_reason"):
                grade["grading_reason"] = final["grading_reason"]
            if (now > stamp(entry["start_utc"]) and final.get("result") in ("CORRECT","INCORRECT","TIE") and
                    (final["home"],final["away"]) == (entry["home"],entry["away"])):
                for field in ("actual_winner","final_home_score","final_away_score"):
                    grade[field] = final[field]
                winner = grade["actual_winner"]
                grade["result"] = "TIE" if not winner else "CORRECT" if winner == entry["predicted_winner"] else "INCORRECT"
                if winner:
                    grade["brier"] = (entry["raw_home_probability"] - int(winner==entry["home"]))**2
            if (grade["result"] == "PENDING" and
                    old_grade.get("result") in ("CORRECT", "INCORRECT", "TIE")):
                grade.setdefault("previous_grade", {field: old_grade.get(field) for field in
                    ("result", "actual_winner", "final_home_score", "final_away_score", "brier")})
            locked.append(grade)
    payload.update(lock_policy=1, lock_lead_minutes=LOCK_LEAD_MINUTES, pick_ledger=ledger, locked_results=locked)
