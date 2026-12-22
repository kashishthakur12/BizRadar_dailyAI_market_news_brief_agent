import sqlite3, datetime as dt

def connect():
    con = sqlite3.connect("bizradar.db")
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS items(
        id INTEGER PRIMARY KEY, url TEXT UNIQUE, title TEXT, summary TEXT, source TEXT,
        sector TEXT, region TEXT, score INTEGER, reason TEXT, method TEXT,
        first_seen TEXT, briefed INTEGER DEFAULT 0)""")
    return con

def save(items):
    with connect() as con:
        for i in items:
            con.execute("""INSERT OR IGNORE INTO items
              (url,title,summary,source,sector,region,score,reason,method,first_seen)
              VALUES(:url,:title,:summary,:source,:sector,:region,:score,:reason,:method,:seen)""",
              {**i, "seen": dt.datetime.now().isoformat(timespec="seconds")})
