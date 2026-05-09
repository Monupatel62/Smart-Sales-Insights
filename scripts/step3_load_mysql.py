"""
scripts/step3_load_mysql.py
============================
Creates the MySQL database schema and loads cleaned sales data.

Prerequisites:
  - MySQL server running locally
  - Edit config.py: MYSQL_CONFIG credentials
  - pip install mysql-connector-python sqlalchemy

Run:
    python scripts/step3_load_mysql.py

Note: This step is OPTIONAL. All other steps work without MySQL.
      Skip to step4 if you don't have MySQL installed.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from config import DATA_CLEANED, MYSQL_CONFIG

try:
    import mysql.connector
    from sqlalchemy import create_engine, text
except ImportError:
    print("  Install: pip install mysql-connector-python sqlalchemy")
    sys.exit(1)

print("=" * 55)
print("  STEP 3 — MySQL Database Loading")
print("=" * 55)

# ─── Create Database ─────────────────────────────────────────────────────────
try:
    conn = mysql.connector.connect(
        host=MYSQL_CONFIG["host"],
        port=MYSQL_CONFIG["port"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
    )
    cur = conn.cursor()
    db  = MYSQL_CONFIG["database"]
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db}` CHARACTER SET utf8mb4")
    conn.commit()
    cur.close()
    conn.close()
    print(f"  Database '{db}' ready.")
except mysql.connector.Error as e:
    print(f"  ERROR: Could not connect to MySQL — {e}")
    print("  Check config.py → MYSQL_CONFIG credentials.")
    sys.exit(1)

# ─── SQLAlchemy Engine ────────────────────────────────────────────────────────
cfg = MYSQL_CONFIG
engine = create_engine(
    f"mysql+mysqlconnector://{cfg['user']}:{cfg['password']}"
    f"@{cfg['host']}:{cfg['port']}/{cfg['database']}",
    echo=False,
)

# ─── Create Tables ────────────────────────────────────────────────────────────
DDL = """
DROP TABLE IF EXISTS sales;
CREATE TABLE sales (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    order_id         VARCHAR(20)   NOT NULL,
    order_date       DATE          NOT NULL,
    customer_id      VARCHAR(20)   NOT NULL,
    sales_rep        VARCHAR(100),
    region           VARCHAR(50)   NOT NULL,
    category         VARCHAR(50)   NOT NULL,
    product          VARCHAR(100)  NOT NULL,
    quantity         INT           NOT NULL,
    unit_price       DECIMAL(10,2) NOT NULL,
    discount         DECIMAL(5,2)  DEFAULT 0.00,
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
    INDEX idx_date     (order_date),
    INDEX idx_region   (region),
    INDEX idx_category (category),
    INDEX idx_product  (product),
    INDEX idx_customer (customer_id),
    INDEX idx_rep      (sales_rep),
    INDEX idx_ym       (year_month)
);
"""

with engine.connect() as con:
    for stmt in DDL.strip().split(";"):
        s = stmt.strip()
        if s:
            con.execute(text(s))
    con.commit()
print("  Table 'sales' created with indexes.")

# ─── Load Data ────────────────────────────────────────────────────────────────
df = pd.read_csv(DATA_CLEANED, parse_dates=["Order_Date"])
df.columns = [c.lower().replace("%","").replace(" ","_").strip("_")
              for c in df.columns]

load_cols = [
    "order_id","order_date","customer_id","sales_rep","region","category",
    "product","quantity","unit_price","discount","sales_amount","cost","profit",
    "year","month","quarter","month_name","year_month","year_quarter",
    "profit_margin_","revenue_per_unit",
]
load_cols = [c for c in load_cols if c in df.columns]
sub = df[load_cols].copy()
sub.columns = [c.replace("profit_margin_","profit_margin") for c in sub.columns]
sub["order_date"] = pd.to_datetime(sub["order_date"]).dt.date

sub.to_sql("sales", con=engine, if_exists="append", index=False, chunksize=500)
print(f"  Loaded {len(sub):,} rows into MySQL.")

# ─── Verify ───────────────────────────────────────────────────────────────────
with engine.connect() as con:
    result = con.execute(text("SELECT COUNT(*) FROM sales")).fetchone()
    print(f"  Row count verified : {result[0]:,}")

print("\n  ── Quick Query Test ──────────────────────────────────")
query = """
SELECT region,
       FORMAT(SUM(sales_amount),2) AS total_sales,
       FORMAT(SUM(profit),2)       AS total_profit,
       COUNT(*)                    AS orders
FROM   sales
GROUP  BY region
ORDER  BY SUM(sales_amount) DESC
"""
with engine.connect() as con:
    result = con.execute(text(query))
    rows   = result.fetchall()
print(f"  {'Region':<12} {'Sales':>16} {'Profit':>16} {'Orders':>8}")
print(f"  {'-'*55}")
for row in rows:
    print(f"  {row[0]:<12} {row[1]:>16} {row[2]:>16} {row[3]:>8}")

print("\n  ✓ MySQL loading complete.")
print("=" * 55)
