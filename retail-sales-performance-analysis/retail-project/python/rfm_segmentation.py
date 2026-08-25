"""
Retail Sales Performance & Inventory Analysis
-----------------------------------------------
Cleans the raw sales data and builds an RFM
(Recency, Frequency, Monetary) customer segmentation.

Run: python rfm_segmentation.py
Output: ../data/customer_segments.csv
"""

import pandas as pd
import numpy as np

# ---------- 1. Load & clean ----------
df = pd.read_csv("../data/retail_sales.csv", parse_dates=["order_date"])

before = len(df)
df = df.drop_duplicates()
print(f"Removed {before - len(df)} duplicate rows")

# Backfill missing unit_price from revenue / quantity where possible
missing_price = df["unit_price"].isna().sum()
df["unit_price"] = df["unit_price"].fillna(round(df["revenue"] / df["quantity"], 2))
print(f"Backfilled {missing_price} missing unit_price values")

# Recompute revenue anywhere it doesn't line up (data-entry safety check)
mismatch = (df["revenue"] - (df["quantity"] * df["unit_price"])).abs() > 0.01
df.loc[mismatch, "revenue"] = round(df["quantity"] * df["unit_price"], 2)
print(f"Corrected {mismatch.sum()} revenue mismatches")

# ---------- 2. RFM calculation ----------
snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)

rfm = df.groupby("customer_id").agg(
    recency=("order_date", lambda x: (snapshot_date - x.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum"),
).reset_index()

# ---------- 3. Score each dimension 1-5 (5 = best) ----------
# Recency: lower is better -> reverse the quantile labels
rfm["r_score"] = pd.qcut(rfm["recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["m_score"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

rfm["rfm_score"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
rfm["rfm_total"] = rfm[["r_score", "f_score", "m_score"]].sum(axis=1)

# ---------- 4. Segment labels ----------
def segment(row):
    if row["rfm_total"] >= 13:
        return "Champions / High Value"
    elif row["rfm_total"] >= 10:
        return "Loyal Customers"
    elif row["r_score"] <= 2 and row["rfm_total"] < 9:
        return "At Risk"
    elif row["f_score"] <= 2 and row["m_score"] <= 2:
        return "Low Engagement"
    else:
        return "Needs Attention"

rfm["segment"] = rfm.apply(segment, axis=1)

rfm = rfm.sort_values("rfm_total", ascending=False)
rfm.to_csv("../data/customer_segments.csv", index=False)

print("\nSegment distribution:")
print(rfm["segment"].value_counts())
print("\nSaved -> data/customer_segments.csv")
