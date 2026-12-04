"""Virtual-only paper ledger. No real-money execution."""
import sqlite3
import math
from datetime import datetime, timezone

class PaperLedger:
    def __init__(self, path="paper.sqlite3"):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS paper (
            id TEXT PRIMARY KEY, day TEXT NOT NULL, stake REAL NOT NULL,
            odds REAL NOT NULL, probability REAL NOT NULL,
            result TEXT, pnl REAL NOT NULL DEFAULT 0)""")
        self.db.commit()

    def summary(self):
        n, wins, risk, pnl = self.db.execute("""SELECT count(*),
            coalesce(sum(result='WIN'),0), coalesce(sum(stake),0),
            coalesce(sum(pnl),0) FROM paper WHERE result IS NOT NULL""").fetchone()
        pending = self.db.execute("SELECT coalesce(sum(stake),0) FROM paper WHERE result IS NULL").fetchone()[0]
        return dict(mode="PAPER_ACTIVE", virtual_bankroll=100+pnl,
                    available=100+pnl-pending, pending=pending, graded=n,
                    win_rate=wins/n if n else None, roi=pnl/risk if risk else None,
                    pnl=pnl, real_money=False)

    def record(self, ticket_id, odds, probability, fraction=.02):
        """Record a single virtual ticket using supplied pregame odds."""
        if not all(math.isfinite(x) for x in (odds, probability, fraction)):
            raise ValueError("Nonfinite input")
        if not (odds>1 and 0<probability<1 and .02<=fraction<=.05):
            raise ValueError("Invalid inputs")
        if probability*odds<=1:
            return False
        day=datetime.now(timezone.utc).date().isoformat()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            s=self.summary()
            used=self.db.execute("SELECT coalesce(sum(stake),0) FROM paper WHERE day=?", (day,)).fetchone()[0]
            # Conservative cap: never exceed 10% of initial or current equity.
            cap=.10*min(100,s["virtual_bankroll"])
            stake=round(s["virtual_bankroll"]*fraction,2)
            if stake<=0 or stake>min(s["available"],cap-used,.75*cap-used)+1e-9:
                return False
            cur=self.db.execute("INSERT OR IGNORE INTO paper(id,day,stake,odds,probability) VALUES(?,?,?,?,?)",
                                (ticket_id,day,stake,odds,probability))
            return cur.rowcount==1

    def settle(self,ticket_id,result):
        if result not in ("WIN","LOSS","PUSH","VOID"):
            raise ValueError("Invalid settlement")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT stake,odds FROM paper WHERE id=? AND result IS NULL",(ticket_id,)).fetchone()
            if row is None:
                return False
            stake,odds=row
            pnl=round(stake*(odds-1),2) if result=="WIN" else -stake if result=="LOSS" else 0
            self.db.execute("UPDATE paper SET result=?,pnl=? WHERE id=?",(result,pnl,ticket_id))
            return True
