import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("results.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        value REAL NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    return conn

def add_result(user_id: int, value: float):
    with connect() as conn:
        conn.execute("INSERT INTO results (user_id, value) VALUES (?, ?)", (user_id, value))

def get_stats(user_id: int):
    with connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*), AVG(value), MAX(value), MIN(value), "
            "SUM(CASE WHEN value < 2 THEN 1 ELSE 0 END) "
            "FROM results WHERE user_id=?", (user_id,)
        ).fetchone()
    count, avg, high, low, below = row
    count, below = count or 0, below or 0
    return {"count": count, "average": avg or 0.0, "maximum": high or 0.0,
            "minimum": low or 0.0, "below_two": below,
            "below_pct": below / count * 100 if count else 0.0}

def get_history(user_id: int, limit: int = 15):
    with connect() as conn:
        rows = conn.execute(
            "SELECT value FROM results WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit)
        ).fetchall()
    return [r[0] for r in rows]

def reset_results(user_id: int):
    with connect() as conn:
        conn.execute("DELETE FROM results WHERE user_id=?", (user_id,))
