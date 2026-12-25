"""Track-only game/segment totals. No winner picks or fabricated betting lines."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from statistics import mean
import math
import re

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
MAX_QUOTE_AGE = timedelta(minutes=30)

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

def american_decimal(value):
    """Convert an explicitly signed American price; do not assume -110."""
    if not isinstance(value,str) or re.fullmatch(r"[+-][0-9]+",value.strip()) is None:
        return None
    try:
        odds=int(value)
        if abs(odds)<100 or abs(odds)>100000: return None
        return round(1+(odds/100 if odds>0 else 100/abs(odds)),8)
    except (ValueError,OverflowError):
        return None


def espn_close_side(market, side):
    entry=market.get(side) if isinstance(market,dict) else None
    close=entry.get("close") if isinstance(entry,dict) else None
    return close if isinstance(close,dict) else {}


def paired_total_prices(quote, line):
    """ESPN scoreboard actual total.over/under.close: same line, same book.
    Open prices, unmatched sides, missing prices, generic spreads are not eligible.
    """
    market=quote.get("total")
    over,under=espn_close_side(market,"over"),espn_close_side(market,"under")
    def matching_line(side, prefix):
        val=side.get("line")
        return (isinstance(val,str) and val.strip().lower().startswith(prefix)
                and number(val.strip()[1:])==line)
    if not matching_line(over,"o") or not matching_line(under,"u"): return None,None
    a,b=american_decimal(over.get("odds")),american_decimal(under.get("odds"))
    return (a,b) if a is not None and b is not None else (None,None)


def espn_moneylines(quotes, observed_utc=None, *, home_id=None, away_id=None):
    """Explicit pregame scoreboard home/away moneyline pair, observation-only."""
    rows=[]
    for q in quotes or []:
        if not isinstance(q,dict): continue
        book=q.get("provider")
        book=book.get("name") if isinstance(book,dict) else None
        if not book: continue
        if home_id is not None or away_id is not None:
            def team_id(side):
                entry=q.get(side+"TeamOdds")
                team=entry.get("team") if isinstance(entry,dict) else None
                return team.get("id") if isinstance(team,dict) else None
            if any(team_id(side) is None or str(team_id(side))!=str(expected)
                   for side,expected in (("home",home_id),("away",away_id))): continue
        ml=q.get("moneyline")
        home=american_decimal(espn_close_side(ml,"home").get("odds"))
        away=american_decimal(espn_close_side(ml,"away").get("odds"))
        if home is None or away is None: continue
        rows.append({"market":"moneyline","bookmaker":book,"source":"ESPN scoreboard",
                     "observed_utc":observed_utc,"updated_utc":q.get("last_update"),
                     "timestamp_basis":"PROVIDER_UPDATE" if q.get("last_update") else "SCOREBOARD_OBSERVATION",
                     "decimal_odds_home":home,"decimal_odds_away":away,"mode":"TRACK_ONLY"})
    return rows


def priced_pair(q):
    prices=[number(q.get(k)) for k in ("decimal_odds_over","decimal_odds_under")]
    return bool(q.get("bookmaker")) and all(v is not None and v>1 for v in prices)


def espn_totals(sport, quotes, observed_utc=None):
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
        over,under=paired_total_prices(quote,line) if book else (None,None)
        out.append({"market":market,"line":line,"bookmaker":book or "ESPN odds feed",
                    "source":"ESPN scoreboard","observed_utc":observed_utc,"updated_utc":quote.get("last_update"),"decimal_odds_over":over,"decimal_odds_under":under})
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

def quote_time(quote):
    # ESPN scoreboard observation is explicit, not an invented bookmaker timestamp.
    # Paid provider updates must carry their provider-supplied market timestamp.
    return timestamp(quote.get("updated_utc") or (quote.get("observed_utc") if quote.get("source")=="ESPN scoreboard" else None))


def fresh_quote(quote, now):
    observed=quote_time(quote)
    return observed is not None and timedelta(0)<=now-observed<=MAX_QUOTE_AGE


def identity_value(value):
    if value is None:
        return ""
    value=str(value).strip()
    return "" if value.casefold() in ("","nan","none","<na>","nat") else value


def event_start_key(row):
    start=timestamp(row.get("start_utc") or row.get("date"))
    return (str(row.get("sport")),str(row.get("event_id")),start.astimezone(timezone.utc).isoformat() if start else None)


def matching_event(forecast, other, *, allow_reversed=False):
    """Strict start and team check. Legacy names only if forecast omitted IDs."""
    left,right=event_start_key(forecast),event_start_key(other)
    if not left[2] or not identity_value(forecast.get("event_id")) or left!=right:
        return False
    ids=tuple(identity_value(forecast.get(k)) for k in ("home_id","away_id"))
    other_ids=tuple(identity_value(other.get(k)) for k in ("home_id","away_id"))
    if any(ids):
        a,b=ids,other_ids
    else:
        a=tuple(identity_value(forecast.get(k)).casefold() for k in ("home","away"))
        b=tuple(identity_value(other.get(k)).casefold() for k in ("home","away"))
    return bool(all(a+b) and a[0]!=a[1] and b[0]!=b[1] and (a==b or (allow_reversed and a==b[::-1])))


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
            valid_quotes=[q for q in quotes if fresh_quote(q,now)]
            q=max(valid_quotes,key=lambda q:(priced_pair(q), quote_time(q), q.get("source")=="The Odds API"),default={})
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
            price=q.get("decimal_odds_"+str(selection).lower()) if selection in ("OVER","UNDER") and priced_pair(q) else None
            rows.append({"sport":sport,"event_id":str(g["event_id"]),"start_utc":start.isoformat(),
                         "prediction_utc":now.isoformat(),"home":g["home"],"away":g["away"],
                         "home_id":str(g["home_id"]),"away_id":str(g["away_id"]),
                         "market":key,"segment":label,"selection":selection,"projected_total":estimate,
                         "line":line,"difference":diff,"home_sample":len(h),"away_sample":len(a),
                         "bookmaker":q.get("bookmaker"),"line_source":q.get("source"),
                         "line_updated_utc":quote_time(q).isoformat() if q else None,
                         "line_timestamp_basis":"PROVIDER_UPDATE" if q.get("updated_utc") else "SCOREBOARD_OBSERVATION" if q else None,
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
