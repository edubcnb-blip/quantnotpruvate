"""Persist observed sportsbook quotes; first observed is not necessarily opening."""
import sqlite3
import math
from datetime import datetime, timezone

def enrich_movements(output, path):
    db=sqlite3.connect(path)
    try:
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS prop_quotes (
                event TEXT, player TEXT, market TEXT, book TEXT, side TEXT,
                observed TEXT, line REAL, odds REAL,
                PRIMARY KEY(event,player,market,book,side,observed))""")
            now=datetime.now(timezone.utc).isoformat()
            for game in output.get("games",[]):
                for row in game.get("player_props",[]):
                    if row.get("odds_fresh") is False: continue  # Do not record a stale cache as a new quote.
                    line=row.get("line"); odds=row.get("decimal_odds")
                    if not isinstance(line,(int,float)) or not isinstance(odds,(int,float)) or not math.isfinite(line) or not math.isfinite(odds) or odds<=1: continue
                    key=(str(game["sport"])+":"+str(game["id"]),row["player"],row["market"],row["bookmaker"],row["side"])
                    db.execute("INSERT OR IGNORE INTO prop_quotes VALUES(?,?,?,?,?,?,?,?)",(*key,now,line,odds))
                    quotes=db.execute("SELECT observed,line,odds FROM prop_quotes WHERE event=? AND player=? AND market=? AND book=? AND side=? ORDER BY observed",key).fetchall()
                    first=quotes[0]; previous=quotes[-2] if len(quotes)>1 else None
                    row["line_movement"]={"first_observed_utc":first[0],"first_observed_line":first[1],"current_line":line,"change_since_first":line-first[1],"change_since_previous":line-previous[1] if previous else None,"first_observed_decimal_odds":first[2],"current_decimal_odds":odds,"observations":len(quotes),"history":[dict(observed_utc=q[0],line=q[1],decimal_odds=q[2]) for q in quotes[-20:]],"note":"First observed quote, not verified opening line"}
    finally:
        db.close()
