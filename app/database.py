import json
import sqlite3  # a small database that comes with Python
from pathlib import Path

# Work out where the project folder is, then where our two files live
ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "sample_orders.json"
DB_PATH = ROOT / "data" / "orders.db"


def build_database(db_path=DB_PATH):
    """Create the database fresh from the JSON list."""
    orders = json.loads(JSON_PATH.read_text())  # read the list
    db = sqlite3.connect(db_path)  # open (or create) the database

    # Remove old tables, then make two empty ones
    db.execute("DROP TABLE IF EXISTS orders")
    db.execute("DROP TABLE IF EXISTS items")
    db.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, order_date TEXT, delivery_date TEXT, status TEXT, channel TEXT)")
    db.execute("CREATE TABLE items (order_id TEXT, item_id INTEGER, category TEXT, price REAL, final_sale INTEGER)")

    # Fill the tables one order at a time. Each "?" is a blank to fill safely
    for o in orders:
        db.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
                   (o["order_id"], o["order_date"], o["delivery_date"], o["status"], o["channel"]))
        for i in o["items"]:
            db.execute("INSERT INTO items VALUES (?, ?, ?, ?, ?)",
                       (o["order_id"], i["item_id"], i["category"], i["price"], i["final_sale"]))

    db.commit() 
    db.close()


def get_order(order_id: str, db_path=DB_PATH):
    """Return one order's facts, or None if it does not exist."""
    # "mode=ro" - read-only: this function cannot change anything
    db = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row  # lets us use column names

    # The "?" treats order_id as plain text, never as a command
    row = db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    if row is None:  # nothing found
        db.close()
        return None

    items = db.execute("SELECT item_id, category, price, final_sale FROM items WHERE order_id = ? ORDER BY item_id", (order_id,)).fetchall()
    db.close()

    order = dict(row)  # turn the row into a labelled list
    order["items"] = [dict(i) for i in items]
    for i in order["items"]:
        i["final_sale"] = bool(i["final_sale"])  # 1/0 becomes True/False
    return order