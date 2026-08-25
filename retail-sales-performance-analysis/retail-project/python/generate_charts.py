"""
Generates quick summary charts from the analysis.
These act as a stand-in for the Power BI dashboard visuals
and are handy to drop straight into the README.

Run: python generate_charts.py
Output: ../dashboard/*.png
"""

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("../data/retail_sales.csv", parse_dates=["order_date"])
seg = pd.read_csv("../data/customer_segments.csv")

plt.style.use("seaborn-v0_8-whitegrid")

# 1. Revenue by region
region_rev = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
plt.figure(figsize=(7, 4))
region_rev.plot(kind="bar", color="#2E5C8A")
plt.title("Total Revenue by Region")
plt.ylabel("Revenue (₹)")
plt.tight_layout()
plt.savefig("../dashboard/revenue_by_region.png", dpi=120)
plt.close()

# 2. Monthly revenue trend
monthly = df.set_index("order_date").resample("ME")["revenue"].sum()
plt.figure(figsize=(8, 4))
monthly.plot(marker="o", color="#2E5C8A")
plt.title("Monthly Revenue Trend")
plt.ylabel("Revenue (₹)")
plt.tight_layout()
plt.savefig("../dashboard/monthly_revenue_trend.png", dpi=120)
plt.close()

# 3. Customer segment distribution
plt.figure(figsize=(7, 4))
seg["segment"].value_counts().plot(kind="barh", color="#4C8C6B")
plt.title("Customer Segments (RFM)")
plt.xlabel("Number of Customers")
plt.tight_layout()
plt.savefig("../dashboard/customer_segments.png", dpi=120)
plt.close()

print("Saved 3 charts to ../dashboard/")
