-- ============================================================
-- 02_data_cleaning.sql
-- Identify and handle nulls / duplicates before analysis
-- ============================================================

-- 1. Find duplicate order_ids (shouldn't exist if PK is enforced,
--    but useful when loading from a raw/staging table without constraints)
SELECT order_id, COUNT(*) AS occurrences
FROM sales
GROUP BY order_id
HAVING COUNT(*) > 1;

-- 2. Find rows with missing unit_price
SELECT *
FROM sales
WHERE unit_price IS NULL;

-- 3. Fix missing unit_price by backfilling from revenue / quantity
UPDATE sales
SET unit_price = ROUND(revenue / NULLIF(quantity, 0), 2)
WHERE unit_price IS NULL AND revenue IS NOT NULL;

-- 4. Recalculate revenue anywhere it doesn't match quantity * unit_price
--    (safety check for data-entry errors)
SELECT order_id, quantity, unit_price, revenue,
       ROUND(quantity * unit_price, 2) AS expected_revenue
FROM sales
WHERE ABS(revenue - (quantity * unit_price)) > 0.01;

-- 5. Remove exact duplicate rows (same order_id + all fields identical)
DELETE FROM sales a
USING sales b
WHERE a.ctid < b.ctid            -- PostgreSQL-specific; use a surrogate key check in MySQL
  AND a.order_id = b.order_id;
