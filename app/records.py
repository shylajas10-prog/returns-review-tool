import sqlite3
from datetime import datetime 
from app.database import ROOT

REVIEWS_PATH = ROOT / "data" / "reviews.db"  # the logbook file
DECISIONS = ["approve", "refuse", "human_review", "ask_for_info"]


def open_logbook(db_path):
    """Open the logbook, creating its table the first time."""
    db = sqlite3.connect(db_path)
    db.execute("CREATE TABLE IF NOT EXISTS reviews (saved_at TEXT, order_id TEXT, recommendation TEXT, "
               "rule_id TEXT, final_decision TEXT, overridden INTEGER, override_reason TEXT, reply TEXT)")
    return db


def save_review(order_id, recommendation, rule_id, final_decision, override_reason, reply, db_path=REVIEWS_PATH):
    """Write one reviewer decision into the logbook."""
    if final_decision not in DECISIONS:
        raise ValueError("Unknown decision.")  # "raise" means stop with an error

    # Did the person disagree with the rules?
    overridden = final_decision != recommendation
    # strip() removes spaces, so a blank reason does not count
    if overridden and not override_reason.strip():
        raise ValueError("Please give a reason for changing the decision.")

    db = open_logbook(db_path)
    db.execute("INSERT INTO reviews VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
               (datetime.now().isoformat(timespec="seconds"), order_id, recommendation, rule_id,
                final_decision, overridden, override_reason.strip(), reply))
    db.commit()  # save
    db.close()


def list_reviews(db_path=REVIEWS_PATH):
    """Read the logbook, newest first."""
    db = open_logbook(db_path)
    db.row_factory = sqlite3.Row  # lets us use column names
    rows = db.execute("SELECT * FROM reviews ORDER BY rowid DESC").fetchall()
    db.close()
    return [dict(row) for row in rows]