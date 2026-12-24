#!/usr/bin/env python3
"""Read-only offline production sports / market-coverage audit; no provider calls."""
import argparse, collections, datetime as dt, json, pathlib
SPORTS = ("NBA", "NFL", "NHL", "NCAAF", "NCAAB")
def load(p):
    return json.loads(pathlib.Path(p).read_text())
def cnt(items, key):
    return dict(collections.Counter(str(x.get(key)) for x in items))
def run(sports, totals, expanded, outcome, as_of=None):
    a, b, c = totals["predictions"], expanded["games"], outcome["predictions"]
    idx = {(x["sport"], x["event_id"]): x for x in b}
    ident = lambda x: (x["sport"], x["event_id"])
    g = {"feeds": sports["feeds"], "sports_updated_utc":sports["updated_utc"],
         "props_health": sports.get("player_props_health", {}),
         "totals_health": totals.get("total_market_health", {}),
         "feed_checks_by_status":cnt([x for x in totals.get("feed_health",[]) if "sport" in x],"status"),
         "model_counts":{"totals":len(a),"expanded":len(b),"outcome":len(c)},
         "total_status_counts":cnt(a,"status"), "total_lines_available":sum(x.get("line") is not None for x in a),
         "total_decimal_prices_available":sum(x.get("decimal_odds") is not None for x in a),
         "full_game_lines_available":sum(x.get("market")=="totals" and x.get("line") is not None for x in a),
         "expanded_duplicate_event_ids":len(b)-len(idx), "totals_unmatched_event_ids":sum(ident(x) not in idx for x in a),
         "outcome_unmatched_exact_identity":sum(
              (ident(x) not in idx or any(x.get(key)!=idx[ident(x)].get(other)
              for key,other in (("home_id","home_id"),("away_id","away_id"),("start_utc","date"))))
              for x in c),
         "line_unmatched":sum(x.get("line") is not None and
           not any(m.get("market")==x["market"] and m.get("line")==x["line"]
                   for m in idx.get(ident(x),{}).get("total_markets", [])) for x in a),
         "outcome_model_version":outcome.get("model_version"),
         "outcome_model_sha256":outcome.get("model_sha256"),
         "outcome_production_certified":outcome.get("production_certified"),
         "outcome_calibrated":outcome.get("calibrated"), "scope":{}}
    for s in SPORTS:
        p=[x for x in a if x["sport"]==s]; ev=[x for x in b if x["sport"]==s]; q=[x for x in c if x["sport"]==s]
        g["scope"][s]={"events":len(ev),"outcome_forecasts":len(q),"totals_rows":len(p),
            "lines":sum(x.get("line") is not None for x in p),"prices":sum(x.get("decimal_odds") is not None for x in p)}
    if as_of:
        delta=dt.datetime.fromisoformat(as_of.replace("Z","+00:00"))-dt.datetime.fromisoformat(sports["updated_utc"].replace("Z","+00:00"))
        g["snapshot_age_minutes"]=round(delta.total_seconds()/60,2)
    return g
def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo-root",type=pathlib.Path,help="Actual repo checkout containing public/*.json")
    group.add_argument("--verified-extract-dir",type=pathlib.Path,help="Reduced read-only fields extracted from exact pinned JSON and job log")
    p.add_argument("--as-of",help="ISO datetime with timezone; only used for snapshot age")
    args=p.parse_args()
    if args.repo_root:
        d=args.repo_root/"public"
        data=[load(d/f) for f in ("sports.json","model_predictions.json","expanded_stats.json","outcome_predictions.json")]
    else:
        d=args.verified_extract_dir; x=load(d/"verified_extract.json")
        data=[load(d/"sports_header_and_props_extract.json"),x["totals"],x["expanded"],x["outcome"]]
    print(json.dumps(run(*data, as_of=args.as_of),indent=2))
if __name__=="__main__":
    main()
