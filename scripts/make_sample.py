import json
import random
from pathlib import Path
import kagglehub
import pandas as pd

random.seed(7)

# Load the three tables
folder = Path(kagglehub.dataset_download("olistbr/brazilian-ecommerce"))
orders = pd.read_csv(folder / "olist_orders_dataset.csv")
items = pd.read_csv(folder / "olist_order_items_dataset.csv")
products = pd.read_csv(folder / "olist_products_dataset.csv")

# Keep only orders that have at least one item
orders = orders[orders["order_id"].isin(items["order_id"])]

# Attach each item's category
items = items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")

# Split orders into "has a delivery date" and "has none"
has_date = orders["order_delivered_customer_date"].notna()
delivered = orders[has_date]
missing = orders[~has_date]  

# Find hygiene orders (health/beauty and perfume, in Portuguese)
hygiene_ids = items[items["product_category_name"].isin(["beleza_saude", "perfumaria"])]["order_id"]
# Find orders with more than one item
counts = items["order_id"].value_counts()
multi_ids = counts[counts > 1].index

# Pick some of each kind and stack them into one table
bought = delivered["order_purchase_timestamp"]
picked = pd.concat([
    delivered[bought < "2018-01-01"].sample(14, random_state=7),   # old policy
    delivered[bought >= "2018-01-01"].sample(14, random_state=7),  # new policy
    missing.sample(6, random_state=7),                             # no date
    delivered[delivered["order_id"].isin(hygiene_ids)].sample(6, random_state=7),
    delivered[delivered["order_id"].isin(multi_ids)].sample(3, random_state=7),
]).drop_duplicates("order_id")  # remove any order picked twice

# Build a clean list, one entry per order
sample = []
for order in picked.itertuples():  # go through the orders one by one
    item_list = []
    for item in items[items["order_id"] == order.order_id].itertuples():
        category = item.product_category_name
        item_list.append({
            "item_id": int(item.order_item_id),
            # use "unknown" if the category cell is empty
            "category": category if pd.notna(category) else "unknown",
            "price": float(item.price),
            # made up: about 1 item in 10 is final sale
            "final_sale": random.random() < 0.1,
        })
    delivery = order.order_delivered_customer_date
    sample.append({
        "order_id": order.order_id,
        "order_date": order.order_purchase_timestamp[:10],  # keep only the date
        "delivery_date": delivery[:10] if pd.notna(delivery) else None,  # None = unknown
        "status": order.order_status,
        "channel": random.choice(["online", "store"]),  # made up
        "items": item_list,
    })

# Four made-up demo orders: (ID, channel, category, delivery date)
demos = [
    ("DEMO-001", "online", "eletronicos", "2018-01-05"),
    ("DEMO-002", "store", "eletronicos", "2018-01-05"),
    ("DEMO-003", "online", "beleza_saude", "2018-01-05"),
    ("DEMO-004", "online", "eletronicos", None),
]
for order_id, channel, category, delivery in demos:
    sample.append({
        "order_id": order_id,
        "order_date": "2017-12-20",
        "delivery_date": delivery,
        "status": "delivered" if delivery else "shipped",
        "channel": channel,
        "items": [{"item_id": 1, "category": category, "price": 100.0, "final_sale": False}],
    })

# DEMO-005: ordered in 2018, so the newer policy (V2) applies
sample.append({
    "order_id": "DEMO-005", "order_date": "2018-03-01", "delivery_date": "2018-03-05",
    "status": "delivered", "channel": "online",
    "items": [{"item_id": 1, "category": "eletronicos", "price": 100.0, "final_sale": False}],
})

# Write the list to a file inside the data folder
Path("data").mkdir(exist_ok=True)
Path("data/sample_orders.json").write_text(json.dumps(sample, indent=2))
print("Saved", len(sample), "orders")