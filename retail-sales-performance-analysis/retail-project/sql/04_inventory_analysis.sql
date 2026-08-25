-- ============================================================
-- 04_inventory_analysis.sql
-- Slow-moving inventory & stock turnover
-- ============================================================

-- 1. Units sold per product vs. current stock on hand
--    turnover_ratio = units_sold / stock_on_hand
--    Low ratio = slow-moving inventory (potential overstock risk)
WITH sold AS (
    SELECT product_name, SUM(quantity) AS units_sold
    FROM sales
    GROUP BY product_name
)
SELECT i.product_name,
       i.category,
       i.stock_on_hand,
       COALESCE(s.units_sold, 0) AS units_sold,
       ROUND(COALESCE(s.units_sold, 0)::DECIMAL / NULLIF(i.stock_on_hand, 0), 2) AS turnover_ratio
FROM product_inventory i
LEFT JOIN sold s ON i.product_name = s.product_name
ORDER BY turnover_ratio ASC;

-- 2. Flag slow-moving products (turnover ratio below 0.5 = selling less
--    than half of what's sitting in stock — restock/markdown candidates)
WITH sold AS (
    SELECT product_name, SUM(quantity) AS units_sold
    FROM sales
    GROUP BY product_name
)
SELECT i.product_name, i.category, i.stock_on_hand,
       COALESCE(s.units_sold, 0) AS units_sold,
       ROUND(COALESCE(s.units_sold, 0)::DECIMAL / NULLIF(i.stock_on_hand, 0), 2) AS turnover_ratio,
       CASE
           WHEN COALESCE(s.units_sold, 0)::DECIMAL / NULLIF(i.stock_on_hand, 0) < 0.5
           THEN 'Slow-Moving'
           ELSE 'Healthy'
       END AS inventory_status
FROM product_inventory i
LEFT JOIN sold s ON i.product_name = s.product_name
ORDER BY turnover_ratio ASC;

-- 3. Category-level stock health summary
SELECT i.category,
       SUM(i.stock_on_hand) AS total_stock,
       SUM(COALESCE(s.units_sold, 0)) AS total_units_sold,
       ROUND(SUM(COALESCE(s.units_sold, 0))::DECIMAL / NULLIF(SUM(i.stock_on_hand), 0), 2) AS category_turnover
FROM product_inventory i
LEFT JOIN (
    SELECT product_name, SUM(quantity) AS units_sold
    FROM sales
    GROUP BY product_name
) s ON i.product_name = s.product_name
GROUP BY i.category
ORDER BY category_turnover ASC;
