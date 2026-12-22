import kagglehub
import pandas as pd
from pathlib import Path

# Download the Olist data 
folder = Path(kagglehub.dataset_download("olistbr/brazilian-ecommerce"))

# Read three of the files. 
orders = pd.read_csv(folder / "olist_orders_dataset.csv")
items = pd.read_csv(folder / "olist_order_items_dataset.csv")
products = pd.read_csv(folder / "olist_products_dataset.csv")

print("orders:", orders.shape)
print("items:", items.shape)
print("products:", products.shape)

print(list(orders.columns))
print(list(items.columns))
print(list(products.columns))

# Count the orders that have no delivery date
print("No delivery date:", orders["order_delivered_customer_date"].isna().sum())