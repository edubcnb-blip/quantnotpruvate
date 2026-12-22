"""Append-only timestamped pregame context reused from existing free feeds."""
import hashlib
import json
from pathlib import Path
import pandas as pd

OUT={"out","inactive","ruled out","injured reserve","ir"}
QUESTIONABLE={"questionable","doubtful","day-to-day","game time decision"}


def persist(directory, records):
    directory=Path(directory)
    count=0
    for r in records:
        if not isinstance(r,dict) or r.get("source") not in ("ESPN_SCOREBOARD","ESPN_EVENT_SUMMARY"): continue
        seen=pd.to_datetime(r.get("observed_utc"),utc=True,errors="coerce")
        start=pd.to_datetime(r.get("start_utc"),utc=True,errors="coerce")
        if pd.isna(seen) or pd.isna(start) or seen>=start or r.get("state")!="pre": continue
        if not all(r.get(k) for k in ("sport","event_id","home_id","away_id")) or r["home_id"]==r["away_id"]: continue
        # Store only normalized evidence, with no athlete names or raw provider payload.
        item={k:r.get(k) for k in ("sport","event_id","home_id","away_id","source","state","neutral_site")}
        item.update(observed_utc=seen.isoformat(),start_utc=start.isoformat())
        if r["source"]=="ESPN_EVENT_SUMMARY":
            statuses={}
            for report in r.get("reported_injuries",[]):
                team=str(report.get("team_id")); athlete=str(report.get("athlete_id",""))
                if team in (str(r["home_id"]),str(r["away_id"])) and athlete:
                    statuses.setdefault(team,{})[athlete]=str(report.get("reported_status","")).lower().strip()
            item["reported_counts"]={team:{"reported_out_count":sum(v in OUT for v in people.values()),
                                          "reported_questionable_count":sum(v in QUESTIONABLE for v in people.values())}
                                     for team,people in statuses.items()}
        key=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
        # One file per event observation avoids rewriting earlier evidence.
        dest=directory/seen.strftime("%Y%m%d")/(key+".json")
        if dest.exists(): continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        tmp=dest.with_suffix(".tmp"); tmp.write_text(json.dumps(item,allow_nan=False)); tmp.replace(dest); count+=1
    return count


def load(directory):
    records=[]
    for f in sorted(Path(directory).glob("*/*.json")):
        r=json.loads(f.read_text())
        for team,m in r.get("reported_counts",{}).items():
            records.append(dict(sport=r["sport"],event_id=r["event_id"],team_id=team,
                                observed_utc=r["observed_utc"],start_utc=r["start_utc"],source=r["source"],metrics=m))
    return records
