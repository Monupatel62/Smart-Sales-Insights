"""
scripts/step4_analysis.py
==========================
Prints a full business-intelligence report from the cleaned data:
  - Overall KPIs
  - Monthly trend (last 12 months)
  - Region-wise performance
  - Category analysis
  - Top 15 products
  - Top 10 customers
  - Year-over-year growth
  - Quarterly breakdown
  - Sales rep leaderboard
  - Discount impact analysis

Run:
    python scripts/step4_analysis.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
import pickle
from config import DATA_CLEANED, ANALYSIS_PKL

df = pd.read_csv(DATA_CLEANED, parse_dates=["Order_Date"])
with open(ANALYSIS_PKL, "rb") as f:
    ar = pickle.load(f)

W = 62
def hdr(title):
    print(f"\n{'═'*W}")
    print(f"  {title}")
    print(f"{'═'*W}")

def tbl(df_in, max_rows=None):
    d = df_in if max_rows is None else df_in.head(max_rows)
    print(d.to_string(index=False))

# ── 1. KPIs ──────────────────────────────────────────────────────────────────
hdr("1.  OVERALL KPIs")
k = ar["kpis"]
print(f"  {'Total Sales':<25} : ${k['total_sales']:>14,.2f}")
print(f"  {'Total Profit':<25} : ${k['total_profit']:>14,.2f}")
print(f"  {'Total Cost':<25} : ${k['total_cost']:>14,.2f}")
print(f"  {'Total Orders':<25} : {k['total_orders']:>15,}")
print(f"  {'Unique Customers':<25} : {k['total_customers']:>15,}")
print(f"  {'Total Units Sold':<25} : {k['total_units']:>15,}")
print(f"  {'Avg Order Value':<25} : ${k['avg_order_value']:>14,.2f}")
print(f"  {'Avg Profit Margin':<25} : {k['avg_margin']:>14.2f}%")

# ── 2. Monthly Trend ─────────────────────────────────────────────────────────
hdr("2.  MONTHLY SALES TREND  (last 12 months)")
m12 = ar["monthly"].tail(12).copy()
m12["Margin_%"] = (m12["Profit"] / m12["Sales"] * 100).round(1)
m12["Sales"]    = m12["Sales"].map("${:,.0f}".format)
m12["Profit"]   = m12["Profit"].map("${:,.0f}".format)
tbl(m12[["YearMonth","Sales","Profit","Orders","Units","Margin_%"]])

# ── 3. Region ────────────────────────────────────────────────────────────────
hdr("3.  REGION-WISE PERFORMANCE")
r = ar["region"].copy()
r["Sales_$"]   = r["Sales"].map("${:>12,.0f}".format)
r["Profit_$"]  = r["Profit"].map("${:>12,.0f}".format)
r["Margin_%"]  = r["Margin"].map("{:.1f}%".format)
r["Share_%"]   = (r["Sales"] / r["Sales"].sum() * 100).map("{:.1f}%".format)
tbl(r[["Region","Sales_$","Profit_$","Orders","Margin_%","Share_%"]])

# ── 4. Category ──────────────────────────────────────────────────────────────
hdr("4.  CATEGORY-WISE ANALYSIS")
c = ar["category"].copy()
c["Sales_$"]  = c["Sales"].map("${:>12,.0f}".format)
c["Profit_$"] = c["Profit"].map("${:>12,.0f}".format)
c["Margin_%"] = c["Margin"].map("{:.1f}%".format)
c["Share_%"]  = c["Sales_Pct"].map("{:.1f}%".format)
tbl(c[["Category","Sales_$","Profit_$","Units","Margin_%","Share_%"]])

# ── 5. Top Products ───────────────────────────────────────────────────────────
hdr("5.  TOP 15 PRODUCTS BY REVENUE")
tp = ar["top_products"].head(15).copy()
tp.insert(0, "Rank", range(1, len(tp)+1))
tp["Sales_$"]  = tp["Sales"].map("${:>10,.0f}".format)
tp["Profit_$"] = tp["Profit"].map("${:>10,.0f}".format)
tp["Margin_%"] = tp["Margin"].map("{:.1f}%".format)
tbl(tp[["Rank","Product","Category","Sales_$","Units","Profit_$","Margin_%"]])

# ── 6. Top Customers ──────────────────────────────────────────────────────────
hdr("6.  TOP 10 CUSTOMERS BY LIFETIME VALUE")
tc = ar["top_customers"].head(10).copy()
tc["LTV_$"]    = tc["Sales"].map("${:>10,.0f}".format)
tc["Profit_$"] = tc["Profit"].map("${:>10,.0f}".format)
tc["Margin_%"] = tc["Margin"].map("{:.1f}%".format)
tbl(tc[["Customer_ID","LTV_$","Orders","Profit_$","Margin_%"]])

# ── 7. YoY Growth ────────────────────────────────────────────────────────────
hdr("7.  YEAR-OVER-YEAR GROWTH")
y = ar["yearly"].copy()
y["Sales_$"]         = y["Sales"].map("${:>12,.0f}".format)
y["Profit_$"]        = y["Profit"].map("${:>12,.0f}".format)
y["Sales_Growth_%"]  = y["Sales_Growth_%"].map(
    lambda x: f"{x:+.1f}%" if pd.notna(x) else "—")
y["Profit_Growth_%"] = y["Profit_Growth_%"].map(
    lambda x: f"{x:+.1f}%" if pd.notna(x) else "—")
tbl(y[["Year","Sales_$","Profit_$","Orders","Sales_Growth_%","Profit_Growth_%"]])

# ── 8. Quarterly ─────────────────────────────────────────────────────────────
hdr("8.  QUARTERLY PERFORMANCE")
q = ar["quarterly"].copy()
q["Sales_$"]  = q["Sales"].map("${:>11,.0f}".format)
q["Profit_$"] = q["Profit"].map("${:>11,.0f}".format)
tbl(q[["YearQuarter","Sales_$","Profit_$","Orders"]])

# ── 9. Sales Rep ─────────────────────────────────────────────────────────────
hdr("9.  SALES REP LEADERBOARD")
sr = ar["sales_rep"].copy()
sr.insert(0, "Rank", range(1, len(sr)+1))
sr["Sales_$"]  = sr["Sales"].map("${:>12,.0f}".format)
sr["Profit_$"] = sr["Profit"].map("${:>12,.0f}".format)
sr["Margin_%"] = sr["Margin"].map("{:.1f}%".format)
tbl(sr[["Rank","Sales_Rep","Sales_$","Profit_$","Orders","Margin_%"]])

# ── 10. Discount Impact ───────────────────────────────────────────────────────
hdr("10. DISCOUNT IMPACT ANALYSIS")
df["Discount_Band"] = pd.cut(
    df["Discount_%"],
    bins=[-1, 0, 5, 10, 15, 20],
    labels=["0% (No Discount)","1-5%","6-10%","11-15%","16-20%"],
)
disc = (df.groupby("Discount_Band", observed=True)
          .agg(Orders=("Order_ID","count"),
               Sales=("Sales_Amount","sum"),
               Margin=("Profit_Margin_%","mean"),
               AvgOrder=("Sales_Amount","mean"))
          .reset_index())
disc["Sales_$"]    = disc["Sales"].map("${:>11,.0f}".format)
disc["Margin_%"]   = disc["Margin"].map("{:.1f}%".format)
disc["AvgOrder_$"] = disc["AvgOrder"].map("${:>8,.0f}".format)
tbl(disc[["Discount_Band","Orders","Sales_$","Margin_%","AvgOrder_$"]])

print(f"\n{'═'*W}")
print("  ✓  Analysis complete")
print(f"{'═'*W}\n")
