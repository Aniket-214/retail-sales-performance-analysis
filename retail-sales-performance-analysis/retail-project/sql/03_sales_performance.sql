-- ============================================================
-- 03_sales_performance.sql
-- Top-performing products, regions, and seasonal demand patterns
-- ============================================================

-- 1. Top 10 products by total revenue
SELECT product_name, category,
       SUM(revenue) AS total_revenue,
       SUM(quantity) AS units_sold
FROM sales
GROUP BY product_name, category
ORDER BY total_revenue DESC
LIMIT 10;

-- 2. Revenue by region
SELECT region,
       SUM(revenue) AS total_revenue,
       COUNT(DISTINCT order_id) AS total_orders,
       ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM sales
GROUP BY region
ORDER BY total_revenue DESC;

-- 3. Best-selling category per region (uses a window function)
SELECT region, category, total_revenue
FROM (
    SELECT region, category,
           SUM(revenue) AS total_revenue,
           RANK() OVER (PARTITION BY region ORDER BY SUM(revenue) DESC) AS rnk
    FROM sales
    GROUP BY region, category
) ranked
WHERE rnk = 1;

-- 4. Monthly revenue trend (seasonality check)
SELECT DATE_TRUNC('month', order_date) AS month,
       SUM(revenue) AS total_revenue
FROM sales
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;

-- 5. Month-over-month revenue growth %
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_date) AS month,
           SUM(revenue) AS total_revenue
    FROM sales
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT month,
       total_revenue,
       LAG(total_revenue) OVER (ORDER BY month) AS prev_month_revenue,
       ROUND(
         100.0 * (total_revenue - LAG(total_revenue) OVER (ORDER BY month))
         / NULLIF(LAG(total_revenue) OVER (ORDER BY month), 0), 2
       ) AS mom_growth_pct
FROM monthly
ORDER BY month;
