"""
scripts/step7_excel_report.py
==============================
Generates a fully formatted, multi-sheet Excel workbook:

  Sheet 1 — Executive Summary   (KPI cards + monthly table + YoY)
  Sheet 2 — Region Analysis      (table + embedded bar chart)
  Sheet 3 — Category Analysis    (table + embedded pie chart)
  Sheet 4 — Top Products         (ranked table + bar chart)
  Sheet 5 — Customer Analysis    (top 25 customers)
  Sheet 6 — Sales Rep            (leaderboard)
  Sheet 7 — Sales Forecast       (table + line chart)
  Sheet 8 — Cleaned Data         (full dataset, filterable)

Run:
    python scripts/step7_excel_report.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import pickle

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList

from config import DATA_CLEANED, ANALYSIS_PKL, DATA_FORECAST, EXCEL_REPORT

# ─── Load Data ───────────────────────────────────────────────────────────────
df = pd.read_csv(DATA_CLEANED, parse_dates=["Order_Date"])
with open(ANALYSIS_PKL, "rb") as f:
    ar = pickle.load(f)
forecast_df = pd.read_csv(DATA_FORECAST)

os.makedirs(os.path.dirname(EXCEL_REPORT), exist_ok=True)
wb = Workbook()
wb.remove(wb.active)   # remove default blank sheet

# ─── Color Constants ─────────────────────────────────────────────────────────
C_DARK   = "1E3A5F"
C_BLUE   = "2563EB"
C_LBLUE  = "DBEAFE"
C_GREEN  = "10B981"
C_LGREEN = "D1FAE5"
C_AMBER  = "F59E0B"
C_LAMBER = "FEF3C7"
C_RED    = "EF4444"
C_WHITE  = "FFFFFF"
C_LGRAY  = "F8FAFC"
C_GRAY   = "64748B"
C_BORD   = "CBD5E1"
PALETTE  = ["2563EB","10B981","F59E0B","EF4444","8B5CF6","06B6D4","F97316","84CC16"]

# ─── Shared Style Helpers ────────────────────────────────────────────────────
thin = Side(style="thin",   color=C_BORD)
med  = Side(style="medium", color=C_DARK)

def fill(color):
    return PatternFill("solid", fgColor=color)

def font(bold=False, size=10, color=C_DARK, italic=False):
    return Font(name="Arial", bold=bold, size=size, color=color, italic=italic)

def align(h="center", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

def border_bottom():
    return Border(bottom=thin)

def set_header(ws, row, col, text, bg=C_DARK, fg=C_WHITE, sz=10, bold=True, center=True):
    c = ws.cell(row=row, column=col, value=text)
    c.font      = font(bold=bold, size=sz, color=fg)
    c.fill      = fill(bg)
    c.alignment = align("center" if center else "left")
    c.border    = Border(bottom=Side(style="medium", color=fg))
    return c

def set_data(ws, row, col, value, fmt=None, bold=False, bg=C_WHITE,
             color=C_DARK, center=False):
    c = ws.cell(row=row, column=col, value=value)
    c.font      = font(bold=bold, size=10, color=color)
    c.fill      = fill(bg)
    c.alignment = align("center" if center else "right")
    c.border    = border_bottom()
    if fmt:
        c.number_format = fmt
    return c

def col_w(ws, col, w):
    ws.column_dimensions[get_column_letter(col)].width = w

def row_h(ws, row, h):
    ws.row_dimensions[row].height = h

def title_row(ws, text, sub="", max_col=10):
    row_h(ws, 1, 44)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c = ws.cell(1, 1, text)
    c.font      = font(bold=True, size=16, color=C_WHITE)
    c.fill      = fill(C_DARK)
    c.alignment = align()
    if sub:
        row_h(ws, 2, 22)
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
        s = ws.cell(2, 1, sub)
        s.font      = font(size=9, color=C_GRAY, italic=True)
        s.fill      = fill(C_LBLUE)
        s.alignment = align()

# Format strings
FM  = '"$"#,##0.00'
FM0 = '"$"#,##0'
PCT = '0.0"%"'
INT = '#,##0'

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 1 — EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("📊 Executive Summary")
ws.sheet_view.showGridLines = False
title_row(ws, "Smart Sales Insights — Executive Summary",
          "2022–2024 Business Performance | Data Analytics Report", max_col=12)

# KPI CARDS — 2 rows × 3 cols
kpis = ar["kpis"]
kpi_items = [
    ("💰  Total Sales",       kpis["total_sales"],      FM0,  C_BLUE,  C_LBLUE),
    ("📈  Total Profit",      kpis["total_profit"],     FM0,  C_GREEN, C_LGREEN),
    ("📦  Total Orders",      kpis["total_orders"],     INT,  C_AMBER, C_LAMBER),
    ("👥  Unique Customers",  kpis["total_customers"],  INT,  C_DARK,  C_LGRAY),
    ("🛒  Avg Order Value",   kpis["avg_order_value"],  FM,   C_BLUE,  C_LBLUE),
    ("💹  Avg Profit Margin", kpis["avg_margin"]/100,  "0.0%",C_GREEN,C_LGREEN),
]
for idx, (lbl, val, fmt, fg, bg) in enumerate(kpi_items):
    col_start = (idx % 3) * 4 + 1
    row_start = 4 + (idx // 3) * 4
    for r in range(4): row_h(ws, row_start + r, 20 if r == 1 else 14)
    for r in range(3):
        ws.merge_cells(start_row=row_start+r, start_column=col_start,
                       end_row=row_start+r, end_column=col_start+2)
    # label
    lc = ws.cell(row_start, col_start, lbl)
    lc.font = font(size=9, color=C_GRAY); lc.fill = fill(bg)
    lc.alignment = align()
    # value
    vc = ws.cell(row_start+1, col_start, val)
    vc.font = font(bold=True, size=18, color=fg); vc.fill = fill(bg)
    vc.number_format = fmt; vc.alignment = align()
    # accent bar
    bc = ws.cell(row_start+2, col_start)
    bc.fill = fill(fg); bc.alignment = align()

# Monthly trend table
tbl_row = 13
row_h(ws, tbl_row, 20)
ws.merge_cells(f"A{tbl_row}:L{tbl_row}")
th = ws.cell(tbl_row, 1, "  📅  Monthly Sales Trend (Last 12 Months)")
th.font = font(bold=True, size=11, color=C_WHITE)
th.fill = fill(C_DARK); th.alignment = align("left")

hdr_row = tbl_row + 1
row_h(ws, hdr_row, 18)
for j, h in enumerate(["Period","Sales","Profit","Orders","Units","Margin %"], 1):
    set_header(ws, hdr_row, j, h, bg=C_BLUE)

m12 = ar["monthly"].tail(12)
for i, row in enumerate(m12.itertuples(), hdr_row + 1):
    row_h(ws, i, 16)
    bg = C_LGRAY if i % 2 == 0 else C_WHITE
    margin = row.Profit / row.Sales if row.Sales else 0
    set_data(ws, i, 1, row.YearMonth, center=True, bg=bg, bold=False)
    set_data(ws, i, 2, row.Sales,   FM0, bg=bg)
    set_data(ws, i, 3, row.Profit,  FM0, bg=bg)
    set_data(ws, i, 4, row.Orders,  INT, bg=bg, center=True)
    set_data(ws, i, 5, row.Units,   INT, bg=bg, center=True)
    set_data(ws, i, 6, margin, "0.0%", bg=bg, center=True,
             color=C_GREEN if margin > 0.5 else C_AMBER)

for c, w in [(1,13),(2,17),(3,17),(4,10),(5,10),(6,12)]:
    col_w(ws, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 2 — REGION ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("🌍 Region Analysis")
ws2.sheet_view.showGridLines = False
title_row(ws2, "Region-wise Sales & Profit Analysis",
          "Geographic performance breakdown with market share", max_col=8)

r = ar["region"].sort_values("Sales", ascending=False).reset_index(drop=True)
total_s = r["Sales"].sum()

hdrs2 = ["Region","Total Sales","Total Profit","Orders","Avg Margin %","Sales Share %"]
for j, h in enumerate(hdrs2, 1):
    set_header(ws2, 4, j, h)

for i, row in enumerate(r.itertuples(), 5):
    row_h(ws2, i, 18)
    bg = C_LGRAY if i % 2 == 0 else C_WHITE
    set_data(ws2, i, 1, row.Region, center=True, bg=bg, bold=True, color=C_DARK)
    set_data(ws2, i, 2, row.Sales,  FM0, bg=bg)
    set_data(ws2, i, 3, row.Profit, FM0, bg=bg)
    set_data(ws2, i, 4, row.Orders, INT, bg=bg, center=True)
    set_data(ws2, i, 5, row.Margin/100, "0.0%", bg=bg, center=True)
    set_data(ws2, i, 6, row.Sales/total_s, "0.0%", bg=bg, center=True)

# Totals row
tr = 5 + len(r)
for j, (val, fmt) in enumerate([(None,None),(total_s,FM0),(r["Profit"].sum(),FM0),
                                  (r["Orders"].sum(),INT)], 1):
    c = ws2.cell(tr, j, "TOTAL" if j == 1 else val)
    c.font = font(bold=True, color=C_WHITE, size=11)
    c.fill = fill(C_BLUE); c.alignment = align()
    if fmt: c.number_format = fmt

# Bar chart
data_ref = Reference(ws2, min_col=2, max_col=3, min_row=4, max_row=4+len(r))
cats_ref  = Reference(ws2, min_col=1, min_row=5, max_row=4+len(r))
chart2 = BarChart(); chart2.type = "col"; chart2.grouping = "clustered"
chart2.title = "Region: Sales vs Profit"; chart2.style = 10
chart2.add_data(data_ref, titles_from_data=True)
chart2.set_categories(cats_ref)
chart2.width = 22; chart2.height = 13
ws2.add_chart(chart2, "H4")

for c, w in [(1,16),(2,18),(3,18),(4,10),(5,16),(6,16)]:
    col_w(ws2, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 3 — CATEGORY ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("📦 Category Analysis")
ws3.sheet_view.showGridLines = False
title_row(ws3, "Category-wise Performance Analysis",
          "Sales, profit, margin and market share by product category", max_col=8)

cat = ar["category"].sort_values("Sales", ascending=False).reset_index(drop=True)
hdrs3 = ["Category","Total Sales","Total Profit","Units Sold","Avg Margin %","Sales Share %"]
for j, h in enumerate(hdrs3, 1):
    set_header(ws3, 4, j, h)

for i, row in enumerate(cat.itertuples(), 5):
    row_h(ws3, i, 18)
    bg = C_LGRAY if i % 2 == 0 else C_WHITE
    set_data(ws3, i, 1, row.Category, center=True, bg=bg, bold=True)
    set_data(ws3, i, 2, row.Sales,  FM0, bg=bg)
    set_data(ws3, i, 3, row.Profit, FM0, bg=bg)
    set_data(ws3, i, 4, row.Units,  INT, bg=bg, center=True)
    set_data(ws3, i, 5, row.Margin/100, "0.0%", bg=bg, center=True)
    set_data(ws3, i, 6, row.Sales_Pct/100, "0.0%", bg=bg, center=True)

# Pie chart
pie_data = Reference(ws3, min_col=2, min_row=4, max_row=4+len(cat))
pie_cats = Reference(ws3, min_col=1, min_row=5, max_row=4+len(cat))
pie = PieChart(); pie.title = "Sales Distribution by Category"; pie.style = 10
pie.add_data(pie_data, titles_from_data=True); pie.set_categories(pie_cats)
pie.width = 20; pie.height = 13
ws3.add_chart(pie, "H4")

for c, w in [(1,20),(2,18),(3,18),(4,13),(5,16),(6,16)]:
    col_w(ws3, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 4 — TOP PRODUCTS
# ══════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("🏆 Top Products")
ws4.sheet_view.showGridLines = False
title_row(ws4, "Top Products Performance Report",
          "Ranked by total revenue — all time", max_col=8)

tp = ar["top_products"].head(20).reset_index(drop=True)
hdrs4 = ["Rank","Product","Category","Total Sales","Units","Profit","Margin %"]
for j, h in enumerate(hdrs4, 1):
    set_header(ws4, 4, j, h)

medals = {0:"🥇", 1:"🥈", 2:"🥉"}
for i, row in enumerate(tp.itertuples(), 5):
    row_h(ws4, i, 18)
    rank = i - 4
    bg   = C_LAMBER if rank <= 3 else (C_LGRAY if i % 2 == 0 else C_WHITE)
    bold = rank <= 3
    set_data(ws4, i, 1, medals.get(rank-1, str(rank)), center=True, bg=bg, bold=bold)
    c = ws4.cell(i, 2, row.Product)
    c.font = font(bold=bold); c.fill = fill(bg)
    c.alignment = align("left"); c.border = border_bottom()
    set_data(ws4, i, 3, row.Category, center=True, bg=bg)
    set_data(ws4, i, 4, row.Sales,  FM0, bg=bg, bold=bold)
    set_data(ws4, i, 5, row.Units,  INT, bg=bg, center=True)
    set_data(ws4, i, 6, row.Profit, FM0, bg=bg)
    margin = row.Profit / row.Sales if row.Sales else 0
    set_data(ws4, i, 7, margin, "0.0%", bg=bg, center=True)

# Bar chart
bar_data4 = Reference(ws4, min_col=4, min_row=4, max_row=4+len(tp))
bar_cats4  = Reference(ws4, min_col=2, min_row=5, max_row=4+len(tp))
chart4 = BarChart(); chart4.type = "bar"; chart4.style = 10
chart4.title = "Top 20 Products by Revenue"
chart4.add_data(bar_data4, titles_from_data=True)
chart4.set_categories(bar_cats4)
chart4.width = 22; chart4.height = 16
ws4.add_chart(chart4, "I4")

for c, w in [(1,7),(2,26),(3,18),(4,17),(5,9),(6,17),(7,11)]:
    col_w(ws4, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 5 — CUSTOMER ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("👥 Customer Analysis")
ws5.sheet_view.showGridLines = False
title_row(ws5, "Customer Purchase Analysis",
          "Top 25 customers by lifetime value", max_col=7)

tc = ar["top_customers"].head(25).reset_index(drop=True)
hdrs5 = ["Rank","Customer ID","Lifetime Value","Orders","Total Profit","Avg Order","Margin %"]
for j, h in enumerate(hdrs5, 1):
    set_header(ws5, 4, j, h)

for i, row in enumerate(tc.itertuples(), 5):
    row_h(ws5, i, 17)
    rank = i - 4
    bg   = C_LGRAY if i % 2 == 0 else C_WHITE
    bold = rank <= 3
    set_data(ws5, i, 1, rank, INT, bg=bg, bold=bold, center=True)
    set_data(ws5, i, 2, row.Customer_ID, center=True, bg=bg, bold=bold)
    set_data(ws5, i, 3, row.Sales,  FM0, bg=bg, bold=bold)
    set_data(ws5, i, 4, row.Orders, INT, bg=bg, center=True)
    set_data(ws5, i, 5, row.Profit, FM0, bg=bg)
    avg_order = row.Sales / row.Orders if row.Orders else 0
    set_data(ws5, i, 6, avg_order, FM0, bg=bg)
    set_data(ws5, i, 7, row.Margin/100, "0.0%", bg=bg, center=True)

for c, w in [(1,7),(2,16),(3,18),(4,10),(5,17),(6,16),(7,11)]:
    col_w(ws5, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 6 — SALES REP LEADERBOARD
# ══════════════════════════════════════════════════════════════════════════════
ws6 = wb.create_sheet("🏅 Sales Rep")
ws6.sheet_view.showGridLines = False
title_row(ws6, "Sales Representative Leaderboard",
          "Performance ranking by revenue — all periods", max_col=7)

sr = ar["sales_rep"].reset_index(drop=True)
hdrs6 = ["Rank","Sales Rep","Total Sales","Total Profit","Orders","Avg Deal","Margin %"]
for j, h in enumerate(hdrs6, 1):
    set_header(ws6, 4, j, h)

for i, row in enumerate(sr.itertuples(), 5):
    row_h(ws6, i, 18)
    rank = i - 4
    bg   = C_LGREEN if rank == 1 else (C_LGRAY if i % 2 == 0 else C_WHITE)
    bold = rank <= 3
    set_data(ws6, i, 1, medals.get(rank-1, str(rank)), center=True, bg=bg, bold=bold)
    c = ws6.cell(i, 2, row.Sales_Rep)
    c.font = font(bold=bold); c.fill = fill(bg)
    c.alignment = align("left"); c.border = border_bottom()
    set_data(ws6, i, 3, row.Sales,  FM0, bg=bg, bold=bold)
    set_data(ws6, i, 4, row.Profit, FM0, bg=bg)
    set_data(ws6, i, 5, row.Orders, INT, bg=bg, center=True)
    avg = row.Sales / row.Orders if row.Orders else 0
    set_data(ws6, i, 6, avg, FM0, bg=bg)
    set_data(ws6, i, 7, row.Margin/100, "0.0%", bg=bg, center=True)

for c, w in [(1,7),(2,20),(3,17),(4,17),(5,9),(6,17),(7,11)]:
    col_w(ws6, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 7 — SALES FORECAST
# ══════════════════════════════════════════════════════════════════════════════
ws7 = wb.create_sheet("🔮 Sales Forecast")
ws7.sheet_view.showGridLines = False
title_row(ws7, f"6-Month Sales & Profit Forecast",
          "Scikit-learn Linear Regression | Trained on 2022–2024 monthly data", max_col=9)

# Info box
row_h(ws7, 4, 24)
ws7.merge_cells("A4:I4")
info = ws7.cell(4, 1,
    "📊  Model: Linear Regression  ·  Train set: 80%  ·  "
    "Test set: 20%  ·  Confidence interval: 95%  ·  Horizon: 6 months")
info.font = font(size=9, italic=True, color=C_GRAY)
info.fill = fill(C_LBLUE); info.alignment = align("left")

hdrs7 = ["Period","Pred Sales","Lower 95%","Upper 95%",
          "Pred Profit","Lower 95%","Upper 95%","Margin %","MoM Δ Sales"]
for j, h in enumerate(hdrs7, 1):
    set_header(ws7, 5, j, h)

for i, row in enumerate(forecast_df.itertuples(), 6):
    row_h(ws7, i, 20)
    bg = C_LGREEN if i % 2 == 0 else C_WHITE
    set_data(ws7, i, 1, row.Period, center=True, bg=bg, bold=True, color=C_DARK)
    set_data(ws7, i, 2, row.Predicted_Sales,  FM0, bg=bg, bold=True, color=C_BLUE)
    set_data(ws7, i, 3, row.Sales_Lower_95,   FM0, bg=bg, color=C_GRAY)
    set_data(ws7, i, 4, row.Sales_Upper_95,   FM0, bg=bg, color=C_GRAY)
    set_data(ws7, i, 5, row.Predicted_Profit, FM0, bg=bg, bold=True, color=C_GREEN)
    set_data(ws7, i, 6, row.Profit_Lower_95,  FM0, bg=bg, color=C_GRAY)
    set_data(ws7, i, 7, row.Profit_Upper_95,  FM0, bg=bg, color=C_GRAY)
    set_data(ws7, i, 8, row._8/100, "0.0%", bg=bg, center=True)
    if i > 6:
        c = ws7.cell(i, 9, f"=B{i}-B{i-1}")
        c.number_format = '"$"#,##0;[Red]-"$"#,##0'
        c.font = font(size=10); c.fill = fill(bg)
        c.alignment = align(); c.border = border_bottom()
    else:
        set_data(ws7, i, 9, "—", center=True, bg=bg)

# Totals
tr7 = 6 + len(forecast_df)
row_h(ws7, tr7, 22)
ws7.cell(tr7, 1, "TOTAL").font = font(bold=True, color=C_WHITE, size=11)
ws7.cell(tr7, 1).fill = fill(C_GREEN); ws7.cell(tr7, 1).alignment = align()
for j, col in [(2, "Predicted_Sales"), (5, "Predicted_Profit")]:
    cv = ws7.cell(tr7, j, forecast_df[col].sum())
    cv.number_format = FM0; cv.font = font(bold=True, size=12, color=C_WHITE)
    cv.fill = fill(C_GREEN); cv.alignment = align()

# Line chart
fc_ref  = Reference(ws7, min_col=2, max_col=5, min_row=5, max_row=5+len(forecast_df))
fc_cats = Reference(ws7, min_col=1, min_row=6, max_row=5+len(forecast_df))
lc7 = LineChart(); lc7.title = "Forecast: Sales vs Profit"; lc7.style = 10
lc7.add_data(fc_ref, titles_from_data=True); lc7.set_categories(fc_cats)
lc7.width = 22; lc7.height = 13
ws7.add_chart(lc7, "A16")

for c, w in [(1,11),(2,17),(3,15),(4,15),(5,17),(6,15),(7,15),(8,11),(9,15)]:
    col_w(ws7, c, w)

# ══════════════════════════════════════════════════════════════════════════════
#  SHEET 8 — CLEANED DATA
# ══════════════════════════════════════════════════════════════════════════════
ws8 = wb.create_sheet("📋 Cleaned Data")
ws8.sheet_view.showGridLines = True
title_row(ws8, "Cleaned Sales Dataset",
          f"Total Records: {len(df):,}  |  Columns: {len(df.columns)}  |  "
          "Filtered view — first 1,000 rows", max_col=14)

display_cols = [
    "Order_ID","Order_Date","Customer_ID","Sales_Rep","Region",
    "Category","Product","Quantity","Unit_Price","Discount_%",
    "Sales_Amount","Cost","Profit","Profit_Margin_%",
]
col_fmts = {
    "Unit_Price": FM, "Sales_Amount": FM0, "Cost": FM0, "Profit": FM0,
    "Profit_Margin_%": "0.0%", "Discount_%": '0.0"%"',
    "Quantity": INT,
}

sub = df[display_cols].head(1000)
for j, col in enumerate(display_cols, 1):
    set_header(ws8, 4, j, col.replace("_", " "), sz=9)

for i, row in enumerate(sub.itertuples(index=False), 5):
    row_h(ws8, i, 14)
    bg = C_LGRAY if i % 2 == 0 else C_WHITE
    for j, (col, val) in enumerate(zip(display_cols, row), 1):
        c = ws8.cell(i, j)
        c.value = str(val) if col == "Order_Date" else val
        c.font  = font(size=9, color=C_DARK)
        c.fill  = fill(bg)
        c.alignment = align("center" if col in ["Order_ID","Order_Date",
                              "Customer_ID","Region","Category","Product"] else "right")
        c.border = border_bottom()
        if col in col_fmts: c.number_format = col_fmts[col]

col_widths8 = [14,13,13,16,10,18,24,9,12,10,14,14,14,14]
for c, w in enumerate(col_widths8, 1):
    col_w(ws8, c, w)

ws8.freeze_panes = "A5"
ws8.auto_filter.ref = f"A4:{get_column_letter(len(display_cols))}4"

# ─── Save ────────────────────────────────────────────────────────────────────
try:
    wb.save(EXCEL_REPORT)
except PermissionError:
    print("=" * 55)
    print("  STEP 7 - Excel Report Could Not Be Saved")
    print("=" * 55)
    print(f"  File is locked: {EXCEL_REPORT}")
    print("  Close the Excel workbook or File Explorer preview pane, then rerun:")
    print("      python run_pipeline.py --step 7")
    print("=" * 55)
    sys.exit(1)

print("=" * 55)
print("  STEP 7 — Excel Report Generated")
print("=" * 55)
print(f"  Saved to : {EXCEL_REPORT}")
print(f"  Sheets   : {[s.title for s in wb.worksheets]}")
print("=" * 55)
