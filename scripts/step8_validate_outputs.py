"""
scripts/step8_validate_outputs.py
==================================
Validates the generated project artifacts after the pipeline runs.

Run:
    python scripts/step8_validate_outputs.py
"""

import os
import sys
import pickle

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from openpyxl import load_workbook

from config import ANALYSIS_PKL, CHARTS_DIR, DATA_CLEANED, DATA_FORECAST, DATA_RAW, EXCEL_REPORT


EXPECTED_CHARTS = [
    "01_monthly_trend.png",
    "02_region_performance.png",
    "03_category_analysis.png",
    "04_top_products.png",
    "05_profit_heatmap.png",
    "06_sales_rep.png",
    "07_quarterly_sales.png",
    "08_discount_scatter.png",
    "09_yearly_growth.png",
    "10_sales_forecast.png",
]

EXPECTED_EXCEL_SHEETS = [
    "📊 Executive Summary",
    "🌍 Region Analysis",
    "📦 Category Analysis",
    "🏆 Top Products",
    "👥 Customer Analysis",
    "🏅 Sales Rep",
    "🔮 Sales Forecast",
    "📋 Cleaned Data",
]

EXPECTED_ANALYSIS_KEYS = {
    "kpis",
    "monthly",
    "region",
    "category",
    "top_products",
    "top_customers",
    "yearly",
    "quarterly",
    "sales_rep",
    "customer_segments",
    "customer_segment_summary",
    "product_profitability",
    "discount_summary",
}


def ok(label):
    print(f"  PASS  {label}")


def fail(label, detail):
    raise AssertionError(f"{label}: {detail}")


def assert_file(path, label, min_bytes=1):
    if not os.path.exists(path):
        fail(label, f"missing file at {path}")
    size = os.path.getsize(path)
    if size < min_bytes:
        fail(label, f"file too small ({size} bytes)")
    ok(f"{label} ({size:,} bytes)")


print("=" * 64)
print("  STEP 8 - Output Validation")
print("=" * 64)

assert_file(DATA_RAW, "Raw CSV")
assert_file(DATA_CLEANED, "Cleaned CSV")
assert_file(DATA_FORECAST, "Forecast CSV")
assert_file(ANALYSIS_PKL, "Analysis cache")
assert_file(EXCEL_REPORT, "Excel report", min_bytes=50_000)

cleaned = pd.read_csv(DATA_CLEANED)
forecast = pd.read_csv(DATA_FORECAST)

if cleaned.shape[0] != 3000:
    fail("Cleaned row count", f"expected 3,000 rows, got {cleaned.shape[0]:,}")
ok("Cleaned row count is 3,000")

required_cleaned_cols = {
    "Order_ID",
    "Order_Date",
    "Customer_ID",
    "Sales_Rep",
    "Region",
    "Category",
    "Product",
    "Sales_Amount",
    "Profit",
    "Profit_Margin_%",
    "YearMonth",
}
missing_cols = required_cleaned_cols - set(cleaned.columns)
if missing_cols:
    fail("Cleaned schema", f"missing columns: {sorted(missing_cols)}")
ok("Cleaned schema")

if forecast.shape[0] != 6:
    fail("Forecast horizon", f"expected 6 rows, got {forecast.shape[0]}")
ok("Forecast horizon is 6 months")

if (forecast["Predicted_Sales"] <= 0).any() or (forecast["Predicted_Profit"] <= 0).any():
    fail("Forecast values", "predicted sales/profit must be positive")
ok("Forecast values are positive")

with open(ANALYSIS_PKL, "rb") as f:
    analysis = pickle.load(f)
missing_keys = EXPECTED_ANALYSIS_KEYS - set(analysis.keys())
if missing_keys:
    fail("Analysis cache keys", f"missing keys: {sorted(missing_keys)}")
ok("Analysis cache keys")

chart_failures = []
for chart_name in EXPECTED_CHARTS:
    path = os.path.join(CHARTS_DIR, chart_name)
    if not os.path.exists(path) or os.path.getsize(path) < 10_000:
        chart_failures.append(chart_name)
if chart_failures:
    fail("Chart outputs", f"missing or too small: {chart_failures}")
ok("All 10 chart outputs")

wb = load_workbook(EXCEL_REPORT, read_only=True, data_only=False)
missing_sheets = [name for name in EXPECTED_EXCEL_SHEETS if name not in wb.sheetnames]
if missing_sheets:
    fail("Excel sheets", f"missing sheets: {missing_sheets}")
ok("Excel workbook sheets")

total_sales = cleaned["Sales_Amount"].sum()
total_profit = cleaned["Profit"].sum()
if total_sales <= 0 or total_profit <= 0:
    fail("Business totals", "sales and profit should be positive")
ok(f"Business totals: sales=${total_sales:,.2f}, profit=${total_profit:,.2f}")

print("\n  Validation complete. Project outputs are ready.")
print("=" * 64)
