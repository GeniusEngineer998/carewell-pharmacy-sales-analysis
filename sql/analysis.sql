-- ============================================================
-- CareWell Pharmacy - Sales Analysis (SQL)
-- All data is fictional, created for this portfolio project.
-- Dialect: SQLite. Run from project root using the README commands.
-- Import both the raw and cleaned CSVs before running these queries.

-- ------------------------------------------------------------
-- 0. Data-quality checks (run these on the RAW export first)
-- ------------------------------------------------------------

-- 0a. rows sharing a sale ID (a separate exact-row check is in pandas)
SELECT COUNT(*) - COUNT(DISTINCT sale_id) AS duplicate_rows
FROM raw_sales;

-- 0b. missing prices
SELECT COUNT(*) AS missing_prices
FROM raw_sales
WHERE unit_price IS NULL OR unit_price = '';

-- 0c. inconsistent category spelling
SELECT category, COUNT(*) AS rows
FROM raw_sales
GROUP BY category
ORDER BY category;

-- 0d. impossible quantities (keying errors)
SELECT sale_id, product_id, quantity
FROM raw_sales
WHERE CAST(quantity AS INTEGER) NOT IN (-1, 1, 2, 3);

-- The cleaning steps that fix these issues are documented in the
-- project README and implemented in analysis.py. The queries below
-- run on the cleaned table: sales.

-- ------------------------------------------------------------
-- 1. Headline KPIs
-- ------------------------------------------------------------
SELECT
    ROUND(SUM(line_total), 2)        AS pre_return_sales_usd,
    COUNT(DISTINCT sale_id)          AS transactions,
    SUM(quantity)                    AS items_sold,
    ROUND(SUM(line_total) / COUNT(DISTINCT sale_id), 2) AS avg_sale_value
FROM sales
WHERE CAST(quantity AS INTEGER) > 0;   -- exclude returns

-- Returns are separate lines in the clean data. Their sign reduces sales.
SELECT
    ROUND(SUM(CASE WHEN CAST(quantity AS INTEGER) < 0 THEN -line_total ELSE 0 END), 2) AS refunds_usd,
    ROUND(SUM(line_total), 2) AS net_sales_usd
FROM sales;

-- ------------------------------------------------------------
-- 2. Monthly revenue trend
-- ------------------------------------------------------------
SELECT
    strftime('%Y-%m', sale_date)     AS month,
    ROUND(SUM(line_total), 2)        AS revenue
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY month
ORDER BY month;

-- ------------------------------------------------------------
-- 3. Revenue by category (with share of total)
-- ------------------------------------------------------------
SELECT
    category,
    ROUND(SUM(line_total), 2) AS revenue,
    ROUND(SUM(line_total) * 100.0 /
          (SELECT SUM(line_total) FROM sales WHERE CAST(quantity AS INTEGER) > 0), 1) AS revenue_share_pct
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY category
ORDER BY revenue DESC;

-- ------------------------------------------------------------
-- 4. Top 10 products by revenue
-- ------------------------------------------------------------
SELECT
    product_name,
    SUM(quantity)             AS units_sold,
    ROUND(SUM(line_total), 2) AS revenue
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY product_name
ORDER BY revenue DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 5. Payment mix
-- ------------------------------------------------------------
SELECT
    payment_method,
    ROUND(SUM(line_total) * 100.0 /
          (SELECT SUM(line_total) FROM sales WHERE CAST(quantity AS INTEGER) > 0), 1) AS revenue_share_pct
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY payment_method
ORDER BY revenue_share_pct DESC;

-- ------------------------------------------------------------
-- 6. Busiest weekdays
-- ------------------------------------------------------------
SELECT
    strftime('%w', sale_date) AS weekday_number,
    COUNT(DISTINCT sale_id)   AS transactions
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY weekday_number
ORDER BY transactions DESC;
-- weekday_number: 0 = Sunday ... 6 = Saturday

-- ------------------------------------------------------------
-- 7. Loyalty programme value
-- ------------------------------------------------------------
-- 7a. revenue share from loyalty members
SELECT
    ROUND(SUM(CASE WHEN customer_id <> 'WALK-IN'
                   THEN line_total ELSE 0 END) * 100.0
          / SUM(line_total), 1) AS member_revenue_share_pct
FROM sales
WHERE CAST(quantity AS INTEGER) > 0;

-- 7b. how often do members come back?
WITH member_visits AS (
    SELECT customer_id, COUNT(DISTINCT sale_id) AS visits
    FROM sales
    WHERE customer_id <> 'WALK-IN' AND quantity > 0
    GROUP BY customer_id
)
SELECT
    COUNT(*)                                             AS members,
    ROUND(AVG(visits), 1)                                AS avg_visits_per_member,
    ROUND(SUM(CASE WHEN visits >= 2 THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 1)                                 AS repeat_member_pct
FROM member_visits;

-- ------------------------------------------------------------
-- 8. Seasonal spotlight: Cold & Flu share of revenue by month
-- ------------------------------------------------------------
SELECT
    strftime('%Y-%m', sale_date) AS month,
    ROUND(SUM(CASE WHEN category = 'Cold & Flu'
                   THEN line_total ELSE 0 END) * 100.0
          / SUM(line_total), 1) AS cold_flu_share_pct
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY month
ORDER BY month;

-- ------------------------------------------------------------
-- 9. Which pharmacist serves the most transactions?
-- ------------------------------------------------------------
SELECT
    pharmacist,
    COUNT(DISTINCT sale_id)   AS transactions,
    ROUND(SUM(line_total), 2) AS revenue
FROM sales
WHERE CAST(quantity AS INTEGER) > 0
GROUP BY pharmacist
ORDER BY transactions DESC, pharmacist;
