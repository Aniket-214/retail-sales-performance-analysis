-- ============================================================
-- Retail Sales Performance & Inventory Analysis
-- 01_schema.sql — table definitions
-- Target: PostgreSQL / MySQL (minor syntax tweaks may be needed)
-- ============================================================

DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS product_inventory;

CREATE TABLE sales (
    order_id     INT PRIMARY KEY,
    order_date   DATE NOT NULL,
    customer_id  VARCHAR(10) NOT NULL,
    region       VARCHAR(20) NOT NULL,
    product_name VARCHAR(50) NOT NULL,
    category     VARCHAR(30) NOT NULL,
    quantity     INT NOT NULL,
    unit_price   DECIMAL(10, 2),
    revenue      DECIMAL(12, 2)
);

CREATE TABLE product_inventory (
    product_name  VARCHAR(50) PRIMARY KEY,
    category      VARCHAR(30) NOT NULL,
    stock_on_hand INT NOT NULL
);

-- Load data (psql example — adjust path/client for your setup)
-- \copy sales FROM 'data/retail_sales.csv' DELIMITER ',' CSV HEADER;
-- \copy product_inventory FROM 'data/product_inventory.csv' DELIMITER ',' CSV HEADER;
