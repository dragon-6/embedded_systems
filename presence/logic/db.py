import sqlite3, os, time

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "presence.db")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with get_conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS state_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts REAL NOT NULL,
            old_state TEXT,
            new_state TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS event_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts REAL NOT NULL,
            kind TEXT NOT NULL)""")


def log_state(old, new, ts=None):
    with get_conn() as c:
        c.execute("INSERT INTO state_log (ts, old_state, new_state) VALUES (?,?,?)",
                  (ts or time.time(), old, new))


def log_event(kind, ts=None):
    with get_conn() as c:
        c.execute("INSERT INTO event_log (ts, kind) VALUES (?,?)",
                  (ts or time.time(), kind))