import os  # reads settings from the computer
import sqlite3
from datetime import date
from app.database import ROOT

USAGE_PATH = ROOT / "data" / "usage.db"  # where we keep the count
# Use the setting DAILY_AI_LIMIT if there is one, otherwise 50
DAILY_LIMIT = int(os.getenv("DAILY_AI_LIMIT", "50"))


def take_ai_slot(db_path=USAGE_PATH, limit=DAILY_LIMIT):
    """Return True if one more AI call is allowed today, and count it."""
    today = date.today().isoformat()
    db = sqlite3.connect(db_path)
    db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT PRIMARY KEY, calls INTEGER)")
    db.execute("INSERT OR IGNORE INTO usage VALUES (?, 0)", (today,))  # start today at 0
    # Add 1 only if we are still under the limit
    cursor = db.execute("UPDATE usage SET calls = calls + 1 WHERE day = ? AND calls < ?", (today, limit))
    db.commit()
    allowed = cursor.rowcount == 1  # 1 means the count went up
    db.close()
    return allowed