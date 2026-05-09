"""
scripts/step2_clean_data.py
============================
Loads the raw CSV, performs full data cleaning, and engineers
feature columns used by all downstream scripts.

Cleaning steps:
  1. Drop exact duplicate rows
  2. Fill missing Region  → mode imputation
  3. Fill missing Sales_Rep → "Unassigned"
  4. Fill missing Discount  → 0.0
  5. Parse & validate Order_Date
  6. Remove rows with negative or zero Sales_Amount
  7. Engineer date features (Year, Month, Quarter, etc.)
  8. Compute derived KPIs (Profit_Margin_%, Revenue_Per_Unit)

Run:
    python scripts/step2_clean_data.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
import pickle
from config import DATA_RAW, DATA_CLEANED, ANALYSIS_PKL

# ─── Load ────────────────────────────────────────────────────────────────────
print("=" * 55)
print("  STEP 2 — Data Cleaning & Feature Engineering")
print("=" * 55)

df = pd.read_csv(DATA_RAW)
print(f"\n  Raw records loaded : {len(df):,}")
print(f"  Columns            : {len(df.columns)}")

# ─── Quality Report ──────────────────────────────────────────────────────────
print("\n  ── Quality Issues Found ──────────────────────────────")
missing = df.isnull().sum()
missing = missing[missing > 0]
for col, cnt in missing.items():
    print(f"    Missing {col:15s}: {cnt:4d} ({cnt/len(df)*100:.1f}%)")
print(f"    Duplicate rows     : {df.duplicated().sum():4d}")

# ─── Cleaning ────────────────────────────────────────────────────────────────
before = len(df)
df = df.drop_duplicates()
dropped_dupes = before - len(df)
print(f"\n  ── Cleaning Actions ──────────────────────────────────")
print(f"    Duplicates removed : {dropped_dupes}")

df["Region"]    = df["Region"].fillna(df["Region"].mode()[0])
df["Sales_Rep"] = df["Sales_Rep"].fillna("Unassigned")
df["Discount"]  = df["Discount"].fillna(0.0)

df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
invalid_dates = df["Order_Date"].isna().sum()
df = df.dropna(subset=["Order_Date"])
print(f"    Invalid dates removed : {invalid_dates}")

df = df[df["Sales_Amount"] > 0]
print(f"    Final clean records   : {len(df):,}")

# ─── Feature Engineering ─────────────────────────────────────────────────────
df["Year"]             = df["Order_Date"].dt.year
df["Month"]            = df["Order_Date"].dt.month
df["Quarter"]          = df["Order_Date"].dt.quarter
df["Day"]              = df["Order_Date"].dt.day
df["DayOfWeek"]        = df["Order_Date"].dt.dayofweek   # 0=Mon
df["WeekOfYear"]       = df["Order_Date"].dt.isocalendar().week.astype(int)
df["Month_Name"]       = df["Order_Date"].dt.strftime("%b")
df["YearMonth"]        = df["Order_Date"].dt.to_period("M").astype(str)
df["YearQuarter"]      = df["Year"].astype(str) + "-Q" + df["Quarter"].astype(str)
df["Profit_Margin_%"]  = (df["Profit"] / df["Sales_Amount"] * 100).round(2)
df["Revenue_Per_Unit"] = (df["Sales_Amount"] / df["Quantity"]).round(2)
df["Discount_%"]       = (df["Discount"] * 100).round(1)

# ─── Pre-compute Analysis Tables ─────────────────────────────────────────────
kpis = {
    "total_sales":      df["Sales_Amount"].sum(),
    "total_profit":     df["Profit"].sum(),
    "total_cost":       df["Cost"].sum(),
    "total_orders":     df["Order_ID"].nunique(),
    "total_customers":  df["Customer_ID"].nunique(),
    "avg_order_value":  df["Sales_Amount"].mean(),
    "avg_margin":       df["Profit_Margin_%"].mean(),
    "total_units":      df["Quantity"].sum(),
    "avg_discount":     df["Discount_%"].mean(),
}

monthly = (df.groupby("YearMonth", as_index=False)
             .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                  Orders=("Order_ID","count"), Units=("Quantity","sum"))
             .sort_values("YearMonth"))

kpis["best_month"] = monthly.loc[monthly["Sales"].idxmax(), "YearMonth"]
kpis["worst_month"] = monthly.loc[monthly["Sales"].idxmin(), "YearMonth"]

region = (df.groupby("Region", as_index=False)
            .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                 Orders=("Order_ID","count"), Margin=("Profit_Margin_%","mean"))
            .sort_values("Sales", ascending=False)
            .round(2))

category = (df.groupby("Category", as_index=False)
              .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                   Units=("Quantity","sum"), Margin=("Profit_Margin_%","mean"))
              .sort_values("Sales", ascending=False)
              .round(2))
category["Sales_Pct"] = (category["Sales"] / category["Sales"].sum() * 100).round(1)

top_products = (df.groupby(["Product","Category"], as_index=False)
                  .agg(Sales=("Sales_Amount","sum"), Units=("Quantity","sum"),
                       Profit=("Profit","sum"), Margin=("Profit_Margin_%","mean"))
                  .sort_values("Sales", ascending=False)
                  .round(2))

top_customers = (df.groupby("Customer_ID", as_index=False)
                   .agg(Sales=("Sales_Amount","sum"), Orders=("Order_ID","count"),
                        Profit=("Profit","sum"), Margin=("Profit_Margin_%","mean"))
                   .sort_values("Sales", ascending=False)
                   .round(2))

repeat_customers = int((top_customers["Orders"] > 1).sum())
kpis["repeat_customers"] = repeat_customers
kpis["repeat_customer_rate_%"] = round(repeat_customers / kpis["total_customers"] * 100, 2)

customer_segments = top_customers.copy()
customer_segments["Segment"] = pd.qcut(
    customer_segments["Sales"],
    q=[0, 0.5, 0.8, 1.0],
    labels=["Low Value", "Medium Value", "High Value"],
    duplicates="drop",
)
customer_segment_summary = (customer_segments.groupby("Segment", observed=True)
                              .agg(Customers=("Customer_ID","count"),
                                   Sales=("Sales","sum"),
                                   Profit=("Profit","sum"),
                                   Avg_Orders=("Orders","mean"),
                                   Avg_Margin=("Margin","mean"))
                              .reset_index()
                              .round(2))
customer_segment_summary["Sales_Share_%"] = (
    customer_segment_summary["Sales"] / customer_segment_summary["Sales"].sum() * 100
).round(1)

product_profitability = top_products.copy()
product_profitability["Sales_Rank"] = product_profitability["Sales"].rank(
    method="dense", ascending=False
).astype(int)
product_profitability["Margin_Rank"] = product_profitability["Margin"].rank(
    method="dense", ascending=False
).astype(int)
product_profitability["Signal"] = np.select(
    [
        (product_profitability["Sales_Rank"] <= 10) & (product_profitability["Margin"] < product_profitability["Margin"].median()),
        (product_profitability["Sales_Rank"] > 10) & (product_profitability["Margin"] >= product_profitability["Margin"].quantile(0.75)),
    ],
    ["High Sales / Lower Margin", "Lower Sales / High Margin"],
    default="Balanced",
)

discount_summary = (df.groupby("Discount_%", as_index=False)
                      .agg(Orders=("Order_ID","count"),
                           Sales=("Sales_Amount","sum"),
                           Profit=("Profit","sum"),
                           Avg_Order_Value=("Sales_Amount","mean"),
                           Margin=("Profit_Margin_%","mean"))
                      .sort_values("Discount_%")
                      .round(2))

yearly = (df.groupby("Year", as_index=False)
            .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                 Orders=("Order_ID","count"), Units=("Quantity","sum"))
            .round(2))
yearly["Sales_Growth_%"]  = yearly["Sales"].pct_change().mul(100).round(2)
yearly["Profit_Growth_%"] = yearly["Profit"].pct_change().mul(100).round(2)

quarterly = (df.groupby(["Year","Quarter","YearQuarter"], as_index=False)
               .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                    Orders=("Order_ID","count"))
               .sort_values(["Year","Quarter"])
               .round(2))

sales_rep = (df[df["Sales_Rep"] != "Unassigned"]
               .groupby("Sales_Rep", as_index=False)
               .agg(Sales=("Sales_Amount","sum"), Profit=("Profit","sum"),
                    Orders=("Order_ID","count"), Margin=("Profit_Margin_%","mean"))
               .sort_values("Sales", ascending=False)
               .round(2))

analysis = {
    "kpis": kpis, "monthly": monthly, "region": region,
    "category": category, "top_products": top_products,
    "top_customers": top_customers, "yearly": yearly,
    "quarterly": quarterly, "sales_rep": sales_rep,
    "customer_segments": customer_segments,
    "customer_segment_summary": customer_segment_summary,
    "product_profitability": product_profitability,
    "discount_summary": discount_summary,
}

# ─── Save ────────────────────────────────────────────────────────────────────
os.makedirs(os.path.dirname(DATA_CLEANED), exist_ok=True)
df.to_csv(DATA_CLEANED, index=False)
with open(ANALYSIS_PKL, "wb") as f:
    pickle.dump(analysis, f)

print(f"\n  ── Outputs ───────────────────────────────────────────")
print(f"    Cleaned CSV  : {DATA_CLEANED}")
print(f"    Analysis PKL : {ANALYSIS_PKL}")
print(f"    Final cols   : {len(df.columns)}")
print(f"    Memory usage : {df.memory_usage(deep=True).sum() / 1024:.0f} KB")

print(f"\n  ── Key KPIs ──────────────────────────────────────────")
print(f"    Total Sales     : ${kpis['total_sales']:>13,.2f}")
print(f"    Total Profit    : ${kpis['total_profit']:>13,.2f}")
print(f"    Total Orders    : {kpis['total_orders']:>14,}")
print(f"    Avg Order Value : ${kpis['avg_order_value']:>13,.2f}")
print(f"    Avg Margin      : {kpis['avg_margin']:>13.2f}%")
print(f"    Repeat Customers: {kpis['repeat_customers']:>14,}")
print("=" * 55)
