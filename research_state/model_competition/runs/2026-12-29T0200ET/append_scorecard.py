#!/usr/bin/env python3
"""Deterministically append Dec29 QA results to the verified prior scorecard.
Read-only source; emits new scorecard to stdout. No score if any eligibility gate fails.
"""
import argparse, json, hashlib
from pathlib import Path

PRIOR_BLOB="69dc31442bfc06e6b1724ee0f4835bd6ed6585bc"
PRIOR_COMMIT="f7cce8b49c9db2222e3a5716df2b4596f127cf93"
PIN="069442578430005ecb1ce9c42d31e915e4a08c1b"
PROTOCOL_BLOB="064417a531ca8278b98e297b197063fc099723d6"
RUN="2026-12-29T0200ET"
EXPECTED_WEIGHTS={"log_loss":25,"brier":20,"roi":20,"accuracy":15,"calibration":10,"drawdown":10}
SPORTS=("NBA","NFL","NHL","NCAAB","NCAAF")
TASK_EVIDENCE={
  "07.01":{"status":"VERIFIED_EXISTING","evidence":"Pre-registered protocol v1.0 unchanged; weights/score formulas verified in nine normalization tests."},
  "07.02":{"status":"PASS_SCOPED_DIAGNOSTIC","evidence":"Independent exact frozen replay 1296/1296; 156 metrics and day-block CI endpoint fields match Agent06. Strict promotion eligibility still not established."},
  "07.03":{"status":"BLOCKED","evidence":"Independent gate exit 2: newly trained Torch-enabled Dec28 bundle/cache was restored but is not the original frozen artifact; original hash and cutoff absent, new shadow log observation cannot certify original model, zero strict pairs. Cache byte access separately unavailable; no private ledger read."},
  "07.04":{"status":"BLOCKED","evidence":"No frozen Challenger and zero common eligible events; cannot certify identical data/odds."},
  "07.05":{"status":"PARTIAL","evidence":"Verified event/side/final/capture identity in diagnostic rows; five timestamp-timely locks but publication_verified=false; no historical matched moneyline quote or settlement."},
  "07.06":{"status":"PARTIAL","evidence":"Fixed-seed UTC-day bootstrap of diagnostic metrics and same-incumbent capture stages; no head-to-head paired confidence interval or qualification."},
  "07.07":{"status":"LOCAL_READY_AWAITING_REMOTE_READBACK","evidence":"New dated cumulative scorecard retains all four prior run objects byte-identical in the new formatted scorecard; publication acceptance requires Agent08 remote exact-head readback."},
  "07.08":{"status":"BLOCKED","evidence":"No eligible paired sport cohort or superiority signal; neither model awarded weighted score."},
  "07.09":{"status":"PARTIAL","evidence":"Pre-registered promotion gates; absent two qualifying blocks, statistical superiority, owner approval or verified promotion/rollback evidence. No deployment."},
  "07.10":{"status":"RECOMMENDATION_ISSUED_NO_PROMOTION","evidence":"Independent recommendation HOLD incumbent; no statistically supported switch. Final acceptance of task requires Agent08 review; not a promotion."}
}
def blobsha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\x00"+b).hexdigest()
def trim(v):return {k:v[k] for k in ("n","utc_days","log_loss","brier","accuracy","ece_10","no_calls")}
def main(args):
    prior_bytes=args.prior.read_bytes()
    assert blobsha(prior_bytes)==PRIOR_BLOB, "Prior immutable scorecard blob mismatch"
    old=json.loads(prior_bytes);qa=json.loads(args.qa.read_text());cg=json.loads(args.challenger_gate.read_text())
    assert old["weights"]==EXPECTED_WEIGHTS and old["protocol_commit"]=="a8d653515eb1ee1065e2fb5bff3f8c947cf25316"
    assert [r["run_id"] for r in old["runs"]]==["2026-12-24T0200ET","2026-12-26T0200ET","2026-12-27T0200ET","2026-12-28T0200ET"]
    assert qa["strict_paired_games"]==0 and qa["normalized_score"] is None and not all(qa["strict_competition_gates"].values())
    assert cg["status"]=="BLOCKED" and cg["strict_score"] is None and cg["bundle_sha256"] is None
    assert qa["cohorts"]["original"]["exact_matches_1e_10"]==795 and qa["cohorts"]["locked"]["exact_matches_1e_10"]==501
    assert qa["cohorts"]["locked"]["timely_confirmation_count"]==5 and qa["timestamp_timely_and_publication_verified_count"]==0
    assert qa["normalization_unit_tests_passed"]==9
    receipt_raw=args.receipt.read_bytes(); assert blobsha(receipt_raw)=="eec85509b8f64590d699fb093599f2685c52bf65"
    receipt=json.loads(receipt_raw); assert receipt["run_id"]=="52464964981" and receipt["coverage"]["moneyline_quote_pairs"]==17
    null_metrics={k:None for k in EXPECTED_WEIGHTS};null_metrics["weighted_total"]=None
    c=qa["cohorts"]
    new={
       "run_id":RUN,"date_et":"2026-12-29","source_main":PIN,"source_generated_utc":qa["source_data"]["generated_utc"],
       "model_hashes":{"champion":qa["source_sha256"]["models.zip"],"challenger":None},
       "source_hashes_sha256":qa["source_sha256"],"source_blob_git_sha1":qa["git_blob_sha1"],
       "champion_diagnostic_original":trim(c["original"]["aggregate_diagnostic"]),
       "champion_diagnostic_locked":trim(c["locked"]["aggregate_diagnostic"]),
       "champion_diagnostic_by_sport":{sp:{stage:trim(c[stage]["by_sport"][sp]["metrics"]) for stage in ("original","locked")} for sp in SPORTS},
       "diagnostic_same_event_original_vs_locked":qa["same_event_original_vs_locked"],
       "role_specific_status":{"05":"BLOCKED_NO_AUTHENTIC_ORIGINAL_FROZEN_ARTIFACT_OR_PAIRED_COHORT_NEW_TORCH_CACHE_DISTINCT","06":"PASS_FROZEN_DIAGNOSTIC_REPLAY_NOT_STRICT_COMPETITION","07":"PASS_INDEPENDENT_DIAGNOSTIC_QA_BLOCKED_STRICT_COMPETITION"},
       "competition":{"champion":dict(null_metrics),"challenger":dict(null_metrics),
         "strict_paired_games":0,"strict_paired_games_by_sport":{s:0 for s in SPORTS},
         "timestamp_timely_champion_locked_diagnostic":5,
         "timely_verified_champion_locked":0,"paired_interval":None,"market_quote_coverage":None,"observed_current_run_moneyline_quote_pairs":receipt["coverage"]["moneyline_quote_pairs"],
         "eligible_sports":[],"qualified_blocks":0,"gates":qa["strict_competition_gates"]},
       "independent_review":"PASS_DIAGNOSTIC_INTEGRITY_BLOCKED_COMPETITION","decision":"KEEP_CHAMPION_NO_PROMOTION",
       "reason":[
          "Dec28 model cache 12849107581 restored by Dec29 backend 52464964981. Its provenance is fresh Dec28 training run 52229515327, not the original frozen Challenger. Fresh V4 run 52312534408 deferred train and verify outside approved window. Newly logged shadow pairs belong to the distinct Dec28 model and are excluded. Original frozen bytes/hash/cutoff unverified. No new training or substitution in this evaluation.",
          "Zero original-frozen matched Challenger rows all sports; five Champion time-confirmed locks but no immutable verified publication or strict eligible lock evidence.",
          "No paired historical contemporaneous moneyline quotes/settlement; latest receipt 17 current pairs not evidence of paired historical settlement.",
          "Original training and point-in-time feature lineage uncertified. No formal leakage-free walk-forward head-to-head.",
          "Minimum per-sport sample and date blocks, paired coverage and eligible settled research bets unfulfilled; no component score/composite or statistical superiority.",
          "Archive diagnostics overlap prior days, not independent cumulative matched evidence."
       ],
       "reports":{"champion":f"runs/{RUN}/champion_report_v1.0.md","challenger":f"runs/{RUN}/challenger_report_v1.0.md","review":f"runs/{RUN}/agent07_review_v1.0.md"},
       "role07_task_evidence":TASK_EVIDENCE
    }
    original_runs=json.loads(json.dumps(old["runs"]));old["runs"].append(new)
    assert old["runs"][:-1]==original_runs
    old["cumulative"]={"qualifying_competition_runs":0,"qualifying_blocks":0,"strict_matched_games":0,"champion_weighted_score":None,"challenger_weighted_score":None,"promotion_status":"INELIGIBLE",
      "note":"Dec24, Dec26, Dec27, Dec28 and Dec29 persisted snapshots overlap; not independent paired evaluation blocks. Dec25 immutable report absent as previously documented; no run or results reconstructed. Missing metrics remain null."}
    old["scorecard_revision"]={"date_et":"2026-12-29","prior_report_commit":PRIOR_COMMIT,"prior_scorecard_blob_git_sha1":PRIOR_BLOB,"protocol_blob_git_sha1":PROTOCOL_BLOB,"prior_history_preserved":True,"missing_persisted_report_dates_et":["2026-12-25"],"local_status":"READY_FOR_APPEND_ONLY_REMOTE_COMMIT_AND_READBACK"}
    serialized=json.dumps(old,indent=2,allow_nan=False)+"\n"
    # Verify the original run array prefix EXACT bytes, not merely parsed values.
    marker='  "runs": [\n'
    start=prior_bytes.index(marker.encode())+len(marker)
    tail='\n  ],\n  "cumulative"'
    old_array_end=prior_bytes.index(tail.encode(),start)
    assert serialized.encode()[start:old_array_end]==prior_bytes[start:old_array_end], "Prior serialized run bytes changed"
    print(serialized,end="")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("prior","qa","challenger_gate","receipt"):p.add_argument(n,type=Path)
    main(p.parse_args())
