"""
config.py
Central configuration for Smart Sales Insights project.
Edit MySQL credentials here before running the pipeline.
"""

import os

# ─── Project Paths ──────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DATA_RAW     = os.path.join(BASE_DIR, "data", "raw",     "sales_data_raw.csv")
DATA_CLEANED = os.path.join(BASE_DIR, "data", "cleaned", "sales_data_cleaned.csv")
DATA_FORECAST= os.path.join(BASE_DIR, "data", "cleaned", "sales_forecast.csv")
ANALYSIS_PKL = os.path.join(BASE_DIR, "data", "cleaned", "analysis_results.pkl")
CHARTS_DIR   = os.path.join(BASE_DIR, "reports", "charts")
EXCEL_REPORT = os.path.join(BASE_DIR, "reports", "excel", "Smart_Sales_Insights_Report.xlsx")

# ─── MySQL Configuration ─────────────────────────────────────────────────────
# Update these to match your local MySQL server before running Step 3
MYSQL_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "your_password_here",   # <-- change this
    "database": "smart_sales_db",
}

# ─── Chart Style ─────────────────────────────────────────────────────────────
PALETTE = ["#2563EB", "#10B981", "#F59E0B", "#EF4444",
           "#8B5CF6", "#06B6D4", "#F97316", "#84CC16"]
BLUE    = "#2563EB"
GREEN   = "#10B981"
AMBER   = "#F59E0B"
RED     = "#EF4444"
DARK    = "#1E3A5F"

# ─── Forecast ────────────────────────────────────────────────────────────────
FORECAST_MONTHS = 6
