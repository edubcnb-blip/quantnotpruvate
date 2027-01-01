#!/usr/bin/env python3
"""Append the Jan1 entry to the exact Dec31 immutable scorecard. Stdout only."""
import json,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent
PRIOR_BLOB="d2bbbd6f3f01687865c7a651950565e67471b7f6"
PRIOR_COMMIT="902d3fc33380fd67256a693503591790c1bac4ee"
PROTOCOL_BLOB="064417a531ca8278b98e297b197063fc099723d6"
PIN="6373494f803c24038871e297bcfdfc84383a45c7"
RUN="2027-01-01T0200ET"
WEIGHTS={"log_loss":25,"brier":20,"roi":20,"accuracy":15,"calibration":10,"drawdown":10}
SPORTS=("NBA","NFL","NHL","NCAAB","NCAAF")
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(name):return json.loads((P/name).read_bytes())
def trim(v):return {k:v[k] for k in ("n","utc_days","log_loss","brier","accuracy","ece_10","no_calls")}
def main():
 prior=(P/"prior_scorecard.remote.json").read_bytes();assert blob(prior)==PRIOR_BLOB
 assert prior==(P/"prior_scorecard.json").read_bytes()
 assert blob((P/"protocol.md").read_bytes())==PROTOCOL_BLOB
 old=json.loads(prior);assert old["weights"]==WEIGHTS and old["protocol_commit"]=="a8d653515eb1ee1065e2fb5bff3f8c947cf25316"
 assert [r["run_id"] for r in old["runs"]]==["2026-12-"+x+"T0200ET" for x in ("24","26","27","28","29","30","31")]
 qa=read("qa_replay.json");cg=read("qa_challenger_gate.json");c=qa["cohorts"];assert qa["strict_paired_games"]==0 and qa["normalized_score"] is None and not any(qa["strict_competition_gates"].values())
 assert cg["status"]=="BLOCKED" and cg["bundle_sha256"] is None
 assert c["original"]["exact_matches_1e_10"]==1041 and c["locked"]["exact_matches_1e_10"]==706 and c["locked"]["timely_confirmation_count"]==39 and qa["timestamp_timely_and_publication_verified_count"]==0
 assert qa["normalization_unit_tests_passed"]==9
 receipt_raw=(P/"53100944503.1.json").read_bytes();assert blob(receipt_raw)=="b1cb9f63598551cd4a3e2663ccc2456b1e8b9000";receipt=json.loads(receipt_raw);assert receipt["run_id"]=="53100944503" and receipt["coverage"]["moneyline_quote_pairs"]==22
 null={k:None for k in WEIGHTS};null["weighted_total"]=None
 task={
 "07.01":{"status":"VERIFIED_EXISTING","evidence":"Exact protocol blob and nine normalization assertions; no changes."},
 "07.02":{"status":"PASS_SCOPED_DIAGNOSTIC","evidence":"1,747/1,747 exact archived Champion replay; independent 156 metric/CI endpoints cross-check against role06."},
 "07.03":{"status":"BLOCKED","evidence":"Original frozen package bytes/hash/cutoff unavailable. Dec28 separately trained cache restored by Jan1 run, not original; fresh Dec31 train/verify skipped."},
 "07.04":{"status":"BLOCKED","evidence":"Zero strict original-model paired event rows."},
 "07.05":{"status":"PARTIAL","evidence":"39 eligible timestamp-timely diagnostic lock confirmations, zero verified publications; original outcome locks contain no odds."},
 "07.06":{"status":"PARTIAL","evidence":"10k UTC-day bootstrap descriptive same-event incumbent diagnostics; not Challenger qualification."},
 "07.07":{"status":"LOCAL_READY_AWAITING_REMOTE_READBACK","evidence":"Exact seven prior dated run objects preserved byte-identical; coordinator publishes only dated reports; previous reports and root cumulative unchanged."},
 "07.08":{"status":"BLOCKED","evidence":"Official matched samples zero all sports; no superiority."},
 "07.09":{"status":"PARTIAL","evidence":"Protocol thresholds immutable; no qualifying blocks/promotion; separate owner TRACK_ONLY trial not certification."},
 "07.10":{"status":"RECOMMENDATION_ISSUED_NO_PROMOTION","evidence":"Hold original frozen Champion; no superiority demonstrated; handoff to coordinator."}}
 new={"run_id":RUN,"date_et":"2027-01-01","source_main":PIN,"source_generated_utc":qa["source_data"]["generated_utc"],
      "model_hashes":{"champion":qa["source_sha256"]["models.zip"],"challenger":None},
      "source_hashes_sha256":qa["source_sha256"],"source_blob_git_sha1":qa["git_blob_sha1"],
      "champion_diagnostic_original":trim(c["original"]["aggregate_diagnostic"]),"champion_diagnostic_locked":trim(c["locked"]["aggregate_diagnostic"]),
      "champion_diagnostic_by_sport":{s:{stage:trim(c[stage]["by_sport"][s]["metrics"]) for stage in ("original","locked")} for s in SPORTS},
      "diagnostic_same_event_original_vs_locked":qa["same_event_original_vs_locked"],
      "role_specific_status":{"05":"BLOCKED_NO_AUTHENTIC_ORIGINAL_FROZEN_ARTIFACT_OR_PAIRED_COHORT_NEW_TORCH_CACHE_DISTINCT","06":"PASS_FROZEN_DIAGNOSTIC_REPLAY_NOT_STRICT_COMPETITION","07":"PASS_INDEPENDENT_DIAGNOSTIC_QA_BLOCKED_STRICT_COMPETITION"},
      "competition":{"champion":dict(null),"challenger":dict(null),"strict_paired_games":0,"strict_paired_games_by_sport":dict.fromkeys(SPORTS,0),"timestamp_timely_champion_locked_diagnostic":39,"timely_verified_champion_locked":0,"paired_interval":None,"market_quote_coverage":None,"observed_current_run_moneyline_quote_pairs":22,"eligible_sports":[],"qualified_blocks":0,"gates":qa["strict_competition_gates"]},
      "independent_review":"PASS_DIAGNOSTIC_INTEGRITY_BLOCKED_COMPETITION","decision":"KEEP_CHAMPION_NO_PROMOTION",
      "reason":["Original frozen bundle bytes, hash and cutoff absent. Dec28 trained cache 12849107581 restored by Jan1 backend 53100944503; Dec31 V4 run 52969521875 deferred training outside window. Distinct replacement shadow log evidence excluded; no retraining or substitution.","Zero original strict matched rows all sports; 39 timestamp-timely eligible diagnostic confirmations but zero verified publications.","No paired contemporaneous historical odds/settlement; 22 current quote pairs not qualifying historical evidence.","No verified point-in-time training lineage or formal leakage-free head-to-head; sample/coverage/day/settlement minimums fail.","Archive snapshots overlap previous dates and cannot be pooled. Separate owner-approved TRACK_ONLY trial is not original promotion."],
      "reports":{"champion":f"runs/{RUN}/agent06/champion_report_v1.0.md","challenger":f"runs/{RUN}/agent05/challenger_report_v1.0.md","review":f"runs/{RUN}/agent07/agent07_review_v1.0.md"},"role07_task_evidence":task}
 assert read("qa_crosscheck.json")["champion_metrics_and_ci_fields_compared"]==156
 prior_runs=json.loads(json.dumps(old["runs"]));old["runs"].append(new);assert old["runs"][:-1]==prior_runs
 old["cumulative"]={"qualifying_competition_runs":0,"qualifying_blocks":0,"strict_matched_games":0,"champion_weighted_score":None,"challenger_weighted_score":None,"promotion_status":"INELIGIBLE","note":"Dec24/26/27/28/29/30/31 and Jan1 overlapping reported snapshots are not cumulative matched events. Dec25 missing unchanged; no reconstruction or inferred scores."}
 old["scorecard_revision"]={"date_et":"2027-01-01","prior_report_commit":PRIOR_COMMIT,"prior_scorecard_blob_git_sha1":PRIOR_BLOB,"protocol_blob_git_sha1":PROTOCOL_BLOB,"prior_history_preserved":True,"missing_persisted_report_dates_et":["2026-12-25"],"local_status":"READY_FOR_APPEND_ONLY_REMOTE_COMMIT_AND_READBACK"}
 data=(json.dumps(old,indent=2,allow_nan=False)+"\n").encode()
 start=prior.index(b'  "runs": [\n')+len(b'  "runs": [\n');end=prior.index(b'\n  ],\n  "cumulative"',start)
 assert prior[start:end]==data[start:end],"Previous serialized run objects changed"
 sys.stdout.buffer.write(data)
if __name__=="__main__":main()
