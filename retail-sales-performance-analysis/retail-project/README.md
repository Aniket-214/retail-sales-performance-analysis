# Retail Sales Performance & Inventory Analysis

A retail analytics project analyzing sales performance, inventory health, and
customer value across regions and product categories — built with **SQL**,
**Python**, and **Power BI**.

## Business Questions

1. Which products and regions are driving the most revenue?
2. Which products are slow-moving (overstocked relative to demand)?
3. Which customers are most valuable, and which are at risk of churning?

## Dataset

`data/retail_sales.csv` — ~6,000 synthetic order-level transactions
(order date, customer, region, product, category, quantity, price, revenue).
`data/product_inventory.csv` — current stock-on-hand per product.

> The dataset is synthetically generated (see `python/generate_data.py`) to
> resemble a real retail sales export, including intentional data-quality
> issues (missing prices, duplicate rows) so the cleaning step has real work
> to do. Swap in a real dataset (e.g. a Kaggle retail/superstore dataset) by
> matching the same column structure.

## Project Structure

```
retail-project/
├── data/
│   ├── retail_sales.csv          # raw transaction data
│   ├── product_inventory.csv     # stock-on-hand reference table
│   └── customer_segments.csv     # output of RFM segmentation
├── sql/
│   ├── 01_schema.sql             # table definitions
│   ├── 02_data_cleaning.sql      # null/duplicate handling
│   ├── 03_sales_performance.sql  # top products, regions, seasonality
│   └── 04_inventory_analysis.sql # slow-moving stock, turnover ratio
├── python/
│   ├── generate_data.py          # builds the synthetic dataset
│   ├── rfm_segmentation.py       # cleaning + RFM customer segmentation
│   └── generate_charts.py        # summary charts (stand-in for Power BI visuals)
├── dashboard/
│   └── *.png                     # exported chart images
└── README.md
```

## How It Works

**1. SQL — Sales Performance (`sql/03_sales_performance.sql`)**
Identifies top-performing products, revenue by region, best category per
region (via a `RANK()` window function), and month-over-month growth.

**2. SQL — Inventory Analysis (`sql/04_inventory_analysis.sql`)**
Joins sales against stock-on-hand to compute a turnover ratio
(`units_sold / stock_on_hand`) per product, flagging anything below 0.5 as
slow-moving and a restocking/markdown candidate.

**3. Python — Cleaning & RFM Segmentation (`python/rfm_segmentation.py`)**
- Cleans duplicate rows and backfills missing prices.
- Builds an RFM model per customer:
  - **Recency** — days since last order
  - **Frequency** — number of distinct orders
  - **Monetary** — total revenue from that customer
- Scores each dimension 1–5 with quantile buckets, then segments customers
  into groups like *Champions/High Value*, *Loyal Customers*, *At Risk*, and
  *Low Engagement*.

**4. Power BI Dashboard**
Using `retail_sales.csv`, `product_inventory.csv`, and `customer_segments.csv`
as data sources, build:
- A region map/bar chart of revenue with drill-through to product-level detail
- A stock turnover table conditionally formatted to flag slow-moving products
- A customer segment breakdown (bar/donut) to spot the % of at-risk customers

## Key Findings (from this run)

- The **West** region generated the highest revenue, ~2x the lowest-performing region (East).
- Several products showed a turnover ratio below 0.5 — selling less than half
  their current stock — flagging them as overstock risks.
- RFM segmentation split customers into 5 groups, with a meaningful "At Risk"
  segment worth targeting with re-engagement campaigns.

## How to Run

```bash
cd python
python generate_data.py        # creates data/retail_sales.csv + product_inventory.csv
python rfm_segmentation.py     # cleans data, outputs data/customer_segments.csv
python generate_charts.py      # exports summary charts to dashboard/
```

Then load the CSVs into PostgreSQL/MySQL and run the scripts in `sql/` in
order, or connect Power BI directly to the CSVs for the dashboard.

## Tools Used

SQL (window functions, CTEs, joins) · Python (Pandas, NumPy) · Power BI
