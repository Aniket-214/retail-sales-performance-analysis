"""
Generates a synthetic retail sales dataset for the
Retail Sales Performance & Inventory Analysis project.

Run: python generate_data.py
Output: ../data/retail_sales.csv
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ---- Reference lists ----
REGIONS = ["North", "South", "East", "West", "Central"]

CATEGORIES = {
    "Electronics": ["Wireless Earbuds", "Smartwatch", "Bluetooth Speaker", "Power Bank", "Laptop Stand"],
    "Home & Kitchen": ["Air Fryer", "Non-Stick Pan Set", "Electric Kettle", "Vacuum Cleaner", "Table Lamp"],
    "Apparel": ["Running Shoes", "Denim Jacket", "Cotton T-Shirt", "Formal Shirt", "Winter Jacket"],
    "Beauty": ["Face Serum", "Sunscreen SPF50", "Hair Dryer", "Lipstick Set", "Face Wash"],
    "Sports": ["Yoga Mat", "Dumbbell Set", "Cricket Bat", "Football", "Resistance Bands"],
}

PRODUCTS = [(p, cat) for cat, plist in CATEGORIES.items() for p in plist]

N_CUSTOMERS = 800
N_ORDERS = 6000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 6, 30)

# Give each product a "popularity weight" so some products clearly outsell others
product_weights = np.random.dirichlet(np.ones(len(PRODUCTS)) * 0.6)

# Give each product a stock level (for slow-moving inventory analysis)
product_stock = {p[0]: random.randint(50, 500) for p in PRODUCTS}

# Give each region a demand multiplier
region_weights = {"North": 1.2, "South": 1.0, "East": 0.8, "West": 1.4, "Central": 0.9}

customer_ids = [f"CUST{str(i).zfill(4)}" for i in range(1, N_CUSTOMERS + 1)]

# Some customers are "power buyers" (high frequency), most are casual
customer_activity = np.random.pareto(2.0, N_CUSTOMERS) + 0.5

rows = []
for order_id in range(1, N_ORDERS + 1):
    cust_idx = random.choices(range(N_CUSTOMERS), weights=customer_activity, k=1)[0]
    customer_id = customer_ids[cust_idx]

    product_idx = random.choices(range(len(PRODUCTS)), weights=product_weights, k=1)[0]
    product_name, category = PRODUCTS[product_idx]

    region = random.choices(REGIONS, weights=[region_weights[r] for r in REGIONS], k=1)[0]

    days_range = (END_DATE - START_DATE).days
    # Add mild seasonality: more orders in Oct-Dec (festive/holiday season)
    order_date = START_DATE + timedelta(days=random.randint(0, days_range))
    if order_date.month in (10, 11, 12) and random.random() < 0.4:
        target_month = random.choice([10, 11, 12])
        target_day = min(order_date.day, 28)
        order_date = order_date.replace(month=target_month, day=target_day)

    quantity = np.random.choice([1, 1, 1, 2, 2, 3], p=[0.4, 0.2, 0.15, 0.15, 0.05, 0.05])
    unit_price = round(np.random.uniform(299, 4999), 2)
    revenue = round(quantity * unit_price, 2)

    rows.append({
        "order_id": order_id,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "customer_id": customer_id,
        "region": region,
        "product_name": product_name,
        "category": category,
        "quantity": quantity,
        "unit_price": unit_price,
        "revenue": revenue,
    })

df = pd.DataFrame(rows)

# Add a few messy rows on purpose (nulls/dupes) so cleaning has something to do
messy_idx = np.random.choice(df.index, size=40, replace=False)
df.loc[messy_idx[:20], "unit_price"] = np.nan
df = pd.concat([df, df.sample(15, random_state=1)], ignore_index=True)  # duplicate rows

df.to_csv("../data/retail_sales.csv", index=False)

# Separate inventory reference table (current stock on hand per product)
inv_df = pd.DataFrame([
    {"product_name": p, "category": cat, "stock_on_hand": product_stock[p]}
    for p, cat in PRODUCTS
])
inv_df.to_csv("../data/product_inventory.csv", index=False)

print(f"Generated {len(df)} order rows -> data/retail_sales.csv")
print(f"Generated {len(inv_df)} product inventory rows -> data/product_inventory.csv")
