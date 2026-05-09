"""
scripts/step1_generate_data.py
================================
Generates 3,000 realistic sales records (2022-2024) and saves them as a
raw CSV file with intentional missing values and duplicates so the
cleaning step has something to work on.

Run:
    python scripts/step1_generate_data.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from config import DATA_RAW

random.seed(42)
np.random.seed(42)

# ─── Master Data ─────────────────────────────────────────────────────────────
REGIONS = ["North", "South", "East", "West", "Central"]

PRODUCTS = {
    "Electronics":    [("Laptop Pro",          1200, 2800),
                       ("Wireless Headphones",  120,  450),
                       ("Smartphone X",         700, 1400),
                       ("Tablet Ultra",         500, 1100),
                       ("Smart Watch",          200,  600),
                       ("4K Monitor",           350,  900),
                       ("Mechanical Keyboard",   80,  250)],
    "Furniture":      [("Executive Chair",      300,  900),
                       ("Standing Desk",        450, 1200),
                       ("Bookshelf",             80,  280),
                       ("Conference Table",     600, 1800),
                       ("Filing Cabinet",       120,  350)],
    "Office Supplies":[("Printer Paper (Ream)",   8,   25),
                       ("Stapler Pro Set",        15,   45),
                       ("Pen Bundle 12pk",         8,   22),
                       ("A4 Notebook Pack",       12,   35),
                       ("Whiteboard 120x90",       60,  180)],
    "Clothing":       [("Business Suit",         250,  700),
                       ("Casual Jacket",          80,  260),
                       ("Corporate Shirt",        40,  120),
                       ("Formal Shoes",           90,  280),
                       ("Tie Set x5",             30,   90)],
    "Sports":         [("Yoga Mat Premium",       25,   80),
                       ("Adjustable Dumbbells",   80,  250),
                       ("Running Shoes",          60,  200),
                       ("Whey Protein 2kg",       40,  100),
                       ("Resistance Bands Set",   15,   50)],
}

COST_MARGIN = {
    "Electronics":    0.58,
    "Furniture":      0.42,
    "Office Supplies":0.32,
    "Clothing":       0.48,
    "Sports":         0.38,
}

CUSTOMERS   = [f"CUST-{i:04d}" for i in range(1, 151)]
SALES_REPS  = [
    "Alice Johnson", "Bob Smith",   "Carol White", "David Brown",
    "Eve Davis",     "Frank Wilson","Grace Lee",   "Henry Taylor",
    "Iris Moore",    "Jack Anderson",
]
DISCOUNTS   = [0.00, 0.00, 0.00, 0.05, 0.05, 0.10, 0.15, 0.20]

START_DATE  = datetime(2022, 1, 1)
END_DATE    = datetime(2024, 12, 31)
DAYS_RANGE  = (END_DATE - START_DATE).days

# ─── Generate Records ────────────────────────────────────────────────────────
rows = []
order_counter = 10001

for _ in range(3000):
    category = random.choices(
        list(PRODUCTS.keys()),
        weights=[35, 22, 12, 18, 13]
    )[0]
    name, lo, hi = random.choice(PRODUCTS[category])
    region    = random.choice(REGIONS)
    customer  = random.choice(CUSTOMERS)
    rep       = random.choice(SALES_REPS)
    qty       = random.randint(1, 25)
    unit_price= round(random.uniform(lo, hi), 2)
    discount  = random.choice(DISCOUNTS)
    sale_date = START_DATE + timedelta(days=random.randint(0, DAYS_RANGE))

    # Seasonal boost: Q4 +20%, Q2 +10%
    month = sale_date.month
    if month in (10, 11, 12):
        qty = max(1, int(qty * 1.20))
    elif month in (4, 5, 6):
        qty = max(1, int(qty * 1.10))

    sales_amount = round(qty * unit_price * (1 - discount), 2)
    cost         = round(sales_amount * COST_MARGIN[category], 2)
    profit       = round(sales_amount - cost, 2)

    rows.append({
        "Order_ID":     f"ORD-{order_counter}",
        "Order_Date":   sale_date.strftime("%Y-%m-%d"),
        "Customer_ID":  customer,
        "Sales_Rep":    rep,
        "Region":       region,
        "Category":     category,
        "Product":      name,
        "Quantity":     qty,
        "Unit_Price":   unit_price,
        "Discount":     discount,
        "Sales_Amount": sales_amount,
        "Cost":         cost,
        "Profit":       profit,
    })
    order_counter += 1

df = pd.DataFrame(rows)

# ─── Inject Noise (for cleaning demo) ────────────────────────────────────────
# ~3% missing values in 3 columns
for col in ["Sales_Rep", "Discount", "Region"]:
    mask = df.sample(frac=0.03, random_state=42).index
    df.loc[mask, col] = np.nan

# ~2% duplicate rows
dups = df.sample(frac=0.02, random_state=7)
df   = pd.concat([df, dups], ignore_index=True)
df   = df.sample(frac=1, random_state=99).reset_index(drop=True)

# ─── Save ────────────────────────────────────────────────────────────────────
os.makedirs(os.path.dirname(DATA_RAW), exist_ok=True)
df.to_csv(DATA_RAW, index=False)

print("=" * 55)
print("  STEP 1 — Raw Data Generation")
print("=" * 55)
print(f"  Records generated : {len(df):,}")
print(f"  Date range        : {START_DATE.date()} → {END_DATE.date()}")
print(f"  Categories        : {df['Category'].nunique()}")
print(f"  Products          : {df['Product'].nunique()}")
print(f"  Customers         : {df['Customer_ID'].nunique()}")
print(f"  Missing values    : {df.isnull().sum().sum()}")
print(f"  Duplicate rows    : {df.duplicated().sum()}")
print(f"  Saved to          : {DATA_RAW}")
print("=" * 55)
