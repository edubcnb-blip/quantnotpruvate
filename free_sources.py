"""Small, bounded no-key source checks; not a claim of exhaustive internet coverage."""
from datetime import datetime, timezone
import csv
import io
from zoneinfo import ZoneInfo
from verification_policy import REPORT_HOURS

ET=ZoneInfo("America/New_York")
NHL_SCORE="https://api-web.nhle.com/v1/score/"
NBA_SCORE="https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"
NFL_SCHEDULE="https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"
NCAA_SCORE="https://ncaa-api.henrygd.me/scoreboard/basketball-men/d1/"
NBA_INJURIES="https://www.nba.com/players/injury-report"

def stamp(v):
    try:
        d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
        return d if d.tzinfo else None
    except (ValueError,TypeError): return None

def code(value):
    x=str(value or "").upper()
    return {"LA":"LAK","NJ":"NJD","SJ":"SJS","TB":"TBL","MON":"MTL","UTA":"UTA","UTAH":"UTA","WSH":"WSH","WAS":"WSH"}.get(x,x)

def check(output,session,now):
    local=now.astimezone(ET)
    health={"ESPN":{"status":"OBSERVED","feeds":{s:f.get("status") for s,f in output.get("feeds",{}).items()}},
            "NHL_OFFICIAL_SCORE":{"status":"NOT_DUE"},"NBA_OFFICIAL_INJURY_INDEX":{"status":"NOT_DUE"}}
    if local.hour not in REPORT_HOURS and not 11<=local.hour<23: return health
    day=local.date().isoformat()
    h=health["NHL_OFFICIAL_SCORE"]
    try:
        response=session.get(NHL_SCORE+day,timeout=12)
        response.raise_for_status()
        data=response.json()
        if data.get("currentDate")!=day or not isinstance(data.get("games"),list):
            raise ValueError("Invalid date/schema")
        rows=data["games"]
        eligible=matched=0
        for g in output.get("games",[]):
            t=stamp(g.get("start"))
            if g.get("sport")!="NHL" or t is None or t.astimezone(ET).date()!=local.date() or t<=now: continue
            eligible+=1
            teams=g.get("teams",{})
            def exact(r):
                return (stamp(r.get("startTimeUTC"))==t and all(code(teams.get(side,{}).get("abbreviation")) and
                    code(teams[side]["abbreviation"])==code(r.get(side+"Team",{}).get("abbrev")) for side in ("home","away")))
            hits=[r for r in rows if exact(r)]
            if len(hits)==1:
                matched+=1
                g["independent_schedule_check"]={"status":"MATCHED","source":"NHL official scoreboard","observed_utc":now.isoformat(),"official_id":hits[0].get("id")}
            else:
                g["independent_schedule_check"]={"status":"UNVERIFIED","source":"NHL official scoreboard","observed_utc":now.isoformat()}
        h.update(status="CHECKED",official_games=len(rows),eligible=eligible,matched=matched,observed_utc=now.isoformat())
    except Exception as exc:
        h.update(status="UNAVAILABLE",error_type=type(exc).__name__)
    h=health["NBA_OFFICIAL_INJURY_INDEX"]
    try:
        response=session.get(NBA_INJURIES,timeout=12,headers={"User-Agent":"OmniQuant research source check"})
        response.raise_for_status()
        # An index is not the actual PDF, and does not establish current athlete status.
        if "injury report" not in response.text.lower(): raise ValueError("Unexpected page")
        h.update(status="INDEX_REACHABLE_PDF_NOT_PARSED",observed_utc=now.isoformat(),source=NBA_INJURIES)
    except Exception as exc:
        h.update(status="UNAVAILABLE",error_type=type(exc).__name__,source=NBA_INJURIES)
    def eligible(sport):
        return [g for g in output.get("games",[]) if g.get("sport")==sport and stamp(g.get("start")) is not None
                and stamp(g["start"])>now and stamp(g["start"]).astimezone(ET).date()==local.date()]
    def nba_code(v):
        x=str(v or "").upper()
        return {"GS":"GSW","NY":"NYK","NO":"NOP","SA":"SAS","UTAH":"UTA","WSH":"WAS","PHO":"PHX"}.get(x,x)
    def nfl_code(v):
        x=str(v or "").upper()
        return {"WSH":"WAS","JAX":"JAX","JAC":"JAX","LAR":"LA","LAC":"LAC"}.get(x,x)
    def schedule_check(name,sport,url,parse,match):
        games=eligible(sport)
        h=health[name]={"status":"NO_UPCOMING_MATCHUPS" if not games else "PENDING","eligible":len(games)}
        if not games:return
        try:
            response=session.get(url,timeout=12)
            response.raise_for_status()
            rows=parse(response)
            matched=0
            for g in games:
                hits=[r for r in rows if match(g,r)]
                if len(hits)==1:
                    matched+=1
                    g["independent_schedule_check"]={"status":"MATCHED","source":name,"observed_utc":now.isoformat()}
                else:
                    g["independent_schedule_check"]={"status":"UNVERIFIED","source":name,"observed_utc":now.isoformat()}
            h.update(status="CHECKED",matched=matched,source_games=len(rows),observed_utc=now.isoformat())
        except Exception as exc:
            h.update(status="UNAVAILABLE",error_type=type(exc).__name__)
    def nba_parse(response):
        board=response.json()["scoreboard"]
        if board["gameDate"]!=day or not isinstance(board["games"],list):raise ValueError("Wrong date/schema")
        return board["games"]
    def nba_match(g,r):
        return stamp(r.get("gameTimeUTC"))==stamp(g["start"]) and all(nba_code(g["teams"][side].get("abbreviation")) and
            nba_code(g["teams"][side].get("abbreviation"))==nba_code(r[side+"Team"].get("teamTricode")) for side in ("home","away"))
    schedule_check("NBA_OFFICIAL_SCORE","NBA",NBA_SCORE,nba_parse,nba_match)
    def nfl_parse(response):
        rows=csv.DictReader(io.StringIO(response.text))
        if not {"gameday","gametime","home_team","away_team"}.issubset(rows.fieldnames or []):raise ValueError("Wrong schema")
        return [r for r in rows if r.get("gameday")==day]
    def nfl_match(g,r):
        try:t=datetime.fromisoformat(r["gameday"]+"T"+r["gametime"]).replace(tzinfo=ET)
        except (ValueError,TypeError):return False
        return t==stamp(g["start"]) and all(nfl_code(g["teams"][side].get("abbreviation")) and
            nfl_code(g["teams"][side].get("abbreviation"))==nfl_code(r[side+"_team"]) for side in ("home","away"))
    schedule_check("NFLVERSE_SCHEDULE","NFL",NFL_SCHEDULE,nfl_parse,nfl_match)
    def ncaa_parse(response):
        games=response.json()["games"]
        if not isinstance(games,list):raise ValueError("Wrong schema")
        return [r["game"] for r in games]
    def norm(v):return "".join(x for x in str(v or "").casefold() if x.isalnum())
    def ncaa_match(g,r):
        try:t=datetime.fromtimestamp(int(r["startTimeEpoch"]),timezone.utc)
        except (ValueError,TypeError,KeyError,OverflowError):return False
        return t==stamp(g["start"]) and all(norm(g["teams"][side]["name"]) in {norm(r[side]["names"].get(k)) for k in ("full","short","seo","char6")} for side in ("home","away"))
    schedule_check("NCAA_COMMUNITY_SCORE","NCAAB",NCAA_SCORE+day.replace("-","/")+"/all-conf",ncaa_parse,ncaa_match)
    health["NCAAF_INDEPENDENT_SCHEDULE"]={"status":"ADAPTER_NOT_IMPLEMENTED" if eligible("NCAAF") else "NO_UPCOMING_MATCHUPS"}
    return health
