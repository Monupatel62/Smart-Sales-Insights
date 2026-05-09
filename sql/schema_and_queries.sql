-- =============================================================
--  Smart Sales Insights — MySQL Schema & Analysis Queries
--  Database : smart_sales_db
--  Engine   : InnoDB  |  Charset: utf8mb4
-- =============================================================

-- ── 1. Create & Select Database ──────────────────────────────
CREATE DATABASE IF NOT EXISTS smart_sales_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE smart_sales_db;

-- ── 2. Sales Table ────────────────────────────────────────────
DROP TABLE IF EXISTS sales;
CREATE TABLE sales (
    id               INT           AUTO_INCREMENT PRIMARY KEY,
    order_id         VARCHAR(20)   NOT NULL,
    order_date       DATE          NOT NULL,
    customer_id      VARCHAR(20)   NOT NULL,
    sales_rep        VARCHAR(100),
    region           VARCHAR(50)   NOT NULL,
    category         VARCHAR(50)   NOT NULL,
    product          VARCHAR(100)  NOT NULL,
    quantity         INT           NOT NULL  DEFAULT 1,
    unit_price       DECIMAL(10,2) NOT NULL,
    discount         DECIMAL(5,2)  NOT NULL  DEFAULT 0.00,
    sales_amount     DECIMAL(12,2) NOT NULL,
    cost             DECIMAL(12,2) NOT NULL,
    profit           DECIMAL(12,2) NOT NULL,
    year             SMALLINT,
    month            TINYINT,
    quarter          TINYINT,
    month_name       VARCHAR(5),
    year_month       VARCHAR(8),
    year_quarter     VARCHAR(8),
    profit_margin    DECIMAL(6,2),
    revenue_per_unit DECIMAL(10,2),
    created_at       TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_order_date (order_date),
    INDEX idx_region     (region),
    INDEX idx_category   (category),
    INDEX idx_product    (product),
    INDEX idx_customer   (customer_id),
    INDEX idx_rep        (sales_rep),
    INDEX idx_yearmonth  (year_month),
    INDEX idx_year_qtr   (year, quarter)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── 3. Forecast Table ─────────────────────────────────────────
DROP TABLE IF EXISTS sales_forecast;
CREATE TABLE sales_forecast (
    id               INT           AUTO_INCREMENT PRIMARY KEY,
    period           VARCHAR(8)    NOT NULL,
    predicted_sales  DECIMAL(12,2) NOT NULL,
    sales_lower_95   DECIMAL(12,2),
    sales_upper_95   DECIMAL(12,2),
    predicted_profit DECIMAL(12,2) NOT NULL,
    profit_lower_95  DECIMAL(12,2),
    profit_upper_95  DECIMAL(12,2),
    predicted_margin DECIMAL(6,2),
    created_at       TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =============================================================
--  ANALYSIS QUERIES
-- =============================================================

-- ─────────────────────────────────────────────────────────────
--  Q1  OVERALL KPIs
-- ─────────────────────────────────────────────────────────────
SELECT
    FORMAT(SUM(sales_amount), 2)              AS total_sales,
    FORMAT(SUM(profit), 2)                    AS total_profit,
    FORMAT(SUM(cost), 2)                      AS total_cost,
    FORMAT(SUM(profit) / SUM(sales_amount) * 100, 2)
                                              AS overall_margin_pct,
    COUNT(DISTINCT order_id)                  AS total_orders,
    COUNT(DISTINCT customer_id)               AS unique_customers,
    FORMAT(AVG(sales_amount), 2)              AS avg_order_value,
    SUM(quantity)                             AS total_units_sold
FROM sales;


-- ─────────────────────────────────────────────────────────────
--  Q2  MONTHLY SALES TREND
-- ─────────────────────────────────────────────────────────────
SELECT
    year_month                                AS period,
    FORMAT(SUM(sales_amount), 0)              AS monthly_sales,
    FORMAT(SUM(profit), 0)                    AS monthly_profit,
    FORMAT(SUM(profit)/SUM(sales_amount)*100, 1)
                                              AS margin_pct,
    COUNT(DISTINCT order_id)                  AS order_count,
    SUM(quantity)                             AS units_sold,
    FORMAT(AVG(sales_amount), 0)              AS avg_order_value
FROM  sales
GROUP BY year_month
ORDER BY year_month;


-- ─────────────────────────────────────────────────────────────
--  Q3  REGION-WISE PERFORMANCE
-- ─────────────────────────────────────────────────────────────
SELECT
    region,
    FORMAT(SUM(sales_amount), 0)              AS total_sales,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    COUNT(DISTINCT order_id)                  AS total_orders,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    FORMAT(SUM(sales_amount) * 100.0
           / SUM(SUM(sales_amount)) OVER (), 1)
                                              AS sales_share_pct
FROM  sales
GROUP BY region
ORDER BY SUM(sales_amount) DESC;


-- ─────────────────────────────────────────────────────────────
--  Q4  TOP 10 PRODUCTS
-- ─────────────────────────────────────────────────────────────
SELECT
    RANK() OVER (ORDER BY SUM(sales_amount) DESC)
                                              AS rnk,
    product,
    category,
    FORMAT(SUM(sales_amount), 0)              AS total_sales,
    SUM(quantity)                             AS units_sold,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    FORMAT(AVG(unit_price), 2)                AS avg_unit_price
FROM  sales
GROUP BY product, category
ORDER BY SUM(sales_amount) DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
--  Q5  CATEGORY-WISE ANALYSIS
-- ─────────────────────────────────────────────────────────────
SELECT
    category,
    FORMAT(SUM(sales_amount), 0)              AS total_sales,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    SUM(quantity)                             AS total_units,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    FORMAT(SUM(sales_amount) * 100.0
           / SUM(SUM(sales_amount)) OVER (), 1)
                                              AS sales_share_pct,
    COUNT(DISTINCT product)                   AS product_count,
    COUNT(DISTINCT customer_id)               AS customers_served
FROM  sales
GROUP BY category
ORDER BY SUM(sales_amount) DESC;


-- ─────────────────────────────────────────────────────────────
--  Q6  TOP 10 CUSTOMERS BY LIFETIME VALUE
-- ─────────────────────────────────────────────────────────────
SELECT
    RANK() OVER (ORDER BY SUM(sales_amount) DESC)
                                              AS rnk,
    customer_id,
    FORMAT(SUM(sales_amount), 0)              AS lifetime_value,
    COUNT(DISTINCT order_id)                  AS total_orders,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    FORMAT(AVG(sales_amount), 0)              AS avg_order_value,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    MIN(order_date)                           AS first_purchase,
    MAX(order_date)                           AS last_purchase
FROM  sales
GROUP BY customer_id
ORDER BY SUM(sales_amount) DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
--  Q7  YEAR-OVER-YEAR GROWTH  (window function)
-- ─────────────────────────────────────────────────────────────
WITH yearly AS (
    SELECT
        year,
        SUM(sales_amount) AS sales,
        SUM(profit)       AS profit,
        COUNT(*)          AS orders
    FROM  sales
    GROUP BY year
)
SELECT
    year,
    FORMAT(sales, 0)    AS annual_sales,
    FORMAT(profit, 0)   AS annual_profit,
    orders,
    FORMAT(
        (sales - LAG(sales)   OVER (ORDER BY year))
        / LAG(sales)   OVER (ORDER BY year) * 100, 1
    )                   AS sales_growth_pct,
    FORMAT(
        (profit - LAG(profit) OVER (ORDER BY year))
        / LAG(profit) OVER (ORDER BY year) * 100, 1
    )                   AS profit_growth_pct
FROM  yearly
ORDER BY year;


-- ─────────────────────────────────────────────────────────────
--  Q8  QUARTERLY PERFORMANCE
-- ─────────────────────────────────────────────────────────────
SELECT
    year,
    CONCAT('Q', quarter)                      AS quarter,
    FORMAT(SUM(sales_amount), 0)              AS quarterly_sales,
    FORMAT(SUM(profit), 0)                    AS quarterly_profit,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    COUNT(DISTINCT order_id)                  AS order_count,
    FORMAT(
        SUM(sales_amount) * 100.0
        / SUM(SUM(sales_amount)) OVER (PARTITION BY year), 1
    )                                         AS qtr_share_of_year_pct
FROM  sales
GROUP BY year, quarter
ORDER BY year, quarter;


-- ─────────────────────────────────────────────────────────────
--  Q9  SALES REP LEADERBOARD
-- ─────────────────────────────────────────────────────────────
SELECT
    RANK() OVER (ORDER BY SUM(sales_amount) DESC)
                                              AS rnk,
    sales_rep,
    FORMAT(SUM(sales_amount), 0)              AS total_sales,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    COUNT(DISTINCT order_id)                  AS total_orders,
    FORMAT(AVG(sales_amount), 0)              AS avg_deal_size,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    COUNT(DISTINCT customer_id)               AS customers_handled
FROM  sales
WHERE sales_rep != 'Unassigned'
GROUP BY sales_rep
ORDER BY SUM(sales_amount) DESC;


-- ─────────────────────────────────────────────────────────────
--  Q10  DISCOUNT IMPACT ANALYSIS
-- ─────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN discount = 0.00  THEN '0% — No Discount'
        WHEN discount <= 0.05 THEN '1–5%'
        WHEN discount <= 0.10 THEN '6–10%'
        WHEN discount <= 0.15 THEN '11–15%'
        ELSE                       '16–20%'
    END                                       AS discount_band,
    COUNT(*)                                  AS order_count,
    FORMAT(SUM(sales_amount), 0)              AS total_sales,
    FORMAT(SUM(profit), 0)                    AS total_profit,
    FORMAT(AVG(profit_margin), 1)             AS avg_margin_pct,
    FORMAT(AVG(sales_amount), 0)              AS avg_order_value,
    FORMAT(AVG(quantity), 1)                  AS avg_qty_per_order
FROM  sales
GROUP BY discount_band
ORDER BY MIN(discount);
