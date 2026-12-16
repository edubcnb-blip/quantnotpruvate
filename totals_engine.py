"""Track-only game/segment totals. No winner picks or fabricated betting lines."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from statistics import mean
import math

MODEL_VERSION = "totals_baseline_v1"
MARKETS = {
    "NBA": {"totals": "Full game", "totals_h1": "First half", "totals_h2": "Second half (regulation)"},
    "NFL": {"totals": "Full game", "totals_h1": "First half", "totals_h2": "Second half (regulation)"},
    "NCAAB": {"totals": "Full game", "totals_h1": "First half", "totals_h2": "Second half (regulation)"},
    "NCAAF": {"totals": "Full game", "totals_h1": "First half", "totals_h2": "Second half (regulation)"},
    "NHL": {"totals": "Full game", "totals_p1": "First period", "totals_p2": "Second period", "totals_p3": "Third period"},
}
MIN_GAMES = 3
MAX_GAMES = 10

def number(value):
    if isinstance(value, bool):
        return None
    try:
        n = float(value)
        return n if math.isfinite(n) and n >= 0 else None
    except (TypeError, ValueError):
        return None

def timestamp(value):
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt if dt.tzinfo else None
    except (TypeError, ValueError):
        return None

def line_values(team, count):
    rows = team.get("linescores")
    if not isinstance(rows, list) or len(rows) < count:
        return None
    values = []
    for i,row in enumerate(rows[:count],1):
        if not isinstance(row,dict) or row.get("period",i) != i:
            return None
        value = number(row.get("value"))
        if value is None:
            return None
        values.append(value)
    return values

def final_segments(sport, home, away):
    """Only derive segment scores from actual final line scores, never divide full score."""
    vals = {}
    h,a = number(home.get("score")),number(away.get("score"))
    if h is not None and a is not None:
        vals["totals"] = h+a
    count = 3 if sport=="NHL" else 2 if sport=="NCAAB" else 4
    hparts,aparts = line_values(home,count),line_values(away,count)
    if hparts is None or aparts is None:
        return vals
    periods = [h+a for h,a in zip(hparts,aparts)]
    if "totals" in vals and sum(periods)>vals["totals"]:
        return vals
    if sport=="NHL":
        vals.update({f"totals_p{i+1}":v for i,v in enumerate(periods)})
    else:
        split = count//2
        vals.update(totals_h1=sum(periods[:split]),totals_h2=sum(periods[split:]))
    return vals

def espn_totals(sport, quotes):
    """ESPN's overUnder is full-game unless an explicit canonical segment key is provided."""
    out=[]
    for quote in quotes or []:
        if not isinstance(quote,dict):
            continue
        market = quote.get("market_key") or quote.get("market") or "totals"
        if not isinstance(market,str) or market not in MARKETS.get(sport,{}):
            continue
        line = number(quote.get("overUnder"))
        if line is None or line <= 0:
            continue
        provider=quote.get("provider") or {}
        book=provider.get("name") if isinstance(provider,dict) else None
        out.append({"market":market,"line":line,"bookmaker":book or "ESPN odds feed",
                    "source":"ESPN scoreboard","decimal_odds_over":None,"decimal_odds_under":None})
    return out

def provider_totals(sport, data):
    """Decode only paired over/under sides at the same explicit market and line."""
    out=[]
    for book in data.get("bookmakers",[]) or []:
        for market in book.get("markets",[]) or []:
            key=market.get("key")
            if key not in MARKETS.get(sport,{}):
                continue
            pairs=defaultdict(dict)
            for row in market.get("outcomes",[]) or []:
                line,price=number(row.get("point")),number(row.get("price"))
                side=str(row.get("name","")).casefold()
                if line is not None and line>0 and price is not None and price>1 and side in ("over","under"):
                    pairs[line][side]=price
            for line,sides in pairs.items():
                if set(sides)=={"over","under"}:
                    out.append({"market":key,"line":line,"bookmaker":book.get("title") or book.get("key"),
                                "source":"The Odds API","updated_utc":market.get("last_update"),
                                "decimal_odds_over":sides["over"],"decimal_odds_under":sides["under"]})
    return out

def make_predictions(upcoming, history, now):
    """Balanced recent combined scoring, held out at least 24h, no probability/EV claims."""
    samples=defaultdict(list)
    cutoff=now-timedelta(hours=24)
    for g in history:
        date=timestamp(g.get("date"))
        sport=g.get("sport")
        if date is None or date>cutoff or sport not in MARKETS:
            continue
        for key in MARKETS[sport]:
            value=number(g.get(key))
            if key=="totals" and value is None:
                a,b=number(g.get("home_score")),number(g.get("away_score"))
                if a is not None and b is not None:
                    value=a+b
            if value is None:
                continue
            for team in {str(g.get("home_id")),str(g.get("away_id"))}:
                samples[sport,team,key].append((date,value))
    for values in samples.values():
        values.sort(reverse=True)
    rows=[]
    for g in upcoming:
        start=timestamp(g.get("date"))
        sport=g.get("sport")
        if start is None or start<=now or sport not in MARKETS:
            continue
        for key,label in MARKETS[sport].items():
            h=samples[sport,str(g["home_id"]),key][:MAX_GAMES]
            a=samples[sport,str(g["away_id"]),key][:MAX_GAMES]
            estimate=round((mean(v for _,v in h)+mean(v for _,v in a))/2,2) if min(len(h),len(a))>=MIN_GAMES else None
            quotes=[q for q in g.get("total_markets",[]) if q.get("market")==key and number(q.get("line")) not in (None,0)]
            # A single, clearly attributed quote; no blending price or line across books.
            q=next((q for q in quotes if q.get("source")=="The Odds API"), quotes[0] if quotes else {})
            line=number(q.get("line"))
            diff=round(estimate-line,2) if estimate is not None and line is not None else None
            # No second-half recommendation without confirmed settlement rules; show projection and line.
            if key=="totals_h2":
                status="SECOND_HALF_RULES_UNVERIFIED" if estimate is not None and line is not None else "LINE_UNAVAILABLE" if line is None else "INSUFFICIENT_HISTORY"
                selection=None
            elif estimate is None:
                status,selection="INSUFFICIENT_HISTORY",None
            elif line is None:
                status,selection="LINE_UNAVAILABLE",None
            else:
                threshold=0.5 if sport=="NHL" else 1.0
                selection="OVER" if diff>=threshold else "UNDER" if diff<=-threshold else "PASS"
                status="RESEARCH_LEAN" if selection!="PASS" else "PASS_SMALL_DIFFERENCE"
            price=q.get("decimal_odds_"+str(selection).lower()) if selection in ("OVER","UNDER") else None
            rows.append({"sport":sport,"event_id":str(g["event_id"]),"start_utc":start.isoformat(),
                         "prediction_utc":now.isoformat(),"home":g["home"],"away":g["away"],
                         "market":key,"segment":label,"selection":selection,"projected_total":estimate,
                         "line":line,"difference":diff,"home_sample":len(h),"away_sample":len(a),
                         "bookmaker":q.get("bookmaker"),"line_source":q.get("source"),
                         "decimal_odds":price,"status":status,"model_version":MODEL_VERSION,"mode":"TRACK_ONLY"})
    return rows

def grade_prediction(row, actual):
    """Research evaluation at the recorded line; pushes excluded from hit rate."""
    market=row.get("market")
    if row.get("selection") not in ("OVER","UNDER") or market=="totals_h2":
        return None
    t=number(actual.get(market))
    if t is None and market=="totals":
        a,b=number(actual.get("home_score")),number(actual.get("away_score"))
        if a is not None and b is not None:
            t=a+b
    line=number(row.get("line"))
    if t is None or line is None:
        return None
    return "PUSH" if t==line else "WIN" if (t>line)==(row["selection"]=="OVER") else "LOSS"
