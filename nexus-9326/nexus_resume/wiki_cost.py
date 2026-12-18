"""Local spend attribution. Unknown reservations count against the cap, never as confirmed use."""
from contextlib import closing
import sqlite3

from .research_protocol import require


def table(db, name):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()


def limit(db):
    if not table(db, "wiki_settings"):
        return 10
    return db.execute("SELECT dollars FROM wiki_settings WHERE id=1").fetchone()[0]


def current(path):
    if not path.exists():
        return 10
    with closing(sqlite3.connect(path, timeout=30)) as db:
        return limit(db)


def update(path, dollars, previous):
    require(type(dollars) is int and 1 <= dollars <= 999999 and type(previous) is int, "Invalid budget")
    with closing(sqlite3.connect(path, timeout=30)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        require(previous == limit(db), "Stale budget")
        db.execute("CREATE TABLE IF NOT EXISTS wiki_settings(id INTEGER PRIMARY KEY, dollars INTEGER NOT NULL)")
        db.execute("INSERT OR REPLACE INTO wiki_settings VALUES(1,?)", (dollars,))


def charges(db):
    db.execute("""CREATE TABLE IF NOT EXISTS wiki_charges(
        reservation INTEGER PRIMARY KEY, input_tokens INTEGER, output_tokens INTEGER,
        responses INTEGER NOT NULL DEFAULT 0)""")


def summary(path):
    values = dict(estimated=0, pending=0, legacy=0, responses=0, inputs=0, outputs=0)
    if not path.exists():
        return values
    with closing(sqlite3.connect(path, timeout=30)) as db:
        if not table(db, "reservations"):
            return values
        if not table(db, "wiki_charges"):
            return dict(values, legacy=db.execute("SELECT COALESCE(SUM(amount),0) FROM reservations").fetchone()[0])
        sums = db.execute("""SELECT
            SUM(CASE WHEN c.responses>0 THEN r.amount END),
            SUM(CASE WHEN c.responses=0 THEN r.amount END),
            SUM(CASE WHEN c.reservation IS NULL THEN r.amount END),
            SUM(c.responses), SUM(c.input_tokens), SUM(c.output_tokens)
            FROM reservations r LEFT JOIN wiki_charges c ON r.rowid=c.reservation""").fetchone()
        return {k: v or 0 for k,v in zip(values,sums)}


def hold(guard, charge):
    if guard.approved is not True or type(charge) is not int or charge <= 0:
        raise PermissionError("Unapproved reservation")
    with closing(sqlite3.connect(guard.path, timeout=30)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if guard.limit != guard.approved_limit or (guard.web and guard.limit != limit(db)*1_000_000):
            raise PermissionError("Budget changed")
        db.execute("CREATE TABLE IF NOT EXISTS reservations(amount INTEGER NOT NULL)")
        charges(db)
        total = db.execute("SELECT COALESCE(SUM(amount),0) FROM reservations").fetchone()[0]
        if total + charge > guard.limit:
            raise PermissionError("Budget exhausted")
        row = db.execute("INSERT INTO reservations VALUES (?)", (charge,)).lastrowid
        db.execute("INSERT INTO wiki_charges(reservation) VALUES (?)", (row,))
        return row
