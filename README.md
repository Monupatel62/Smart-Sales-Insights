# 📊 Smart Sales Insights for Data Analytics

A production-ready, end-to-end sales analytics project using **Python · SQL · Excel · Power BI**.

---

## 📁 Project Structure

```
smart_sales_project/
│
├── config.py                          # Central config (paths, MySQL, colors)
├── run_pipeline.py                    # Master runner — one command to run all
├── requirements.txt
│
├── scripts/
│   ├── step1_generate_data.py         # Generate 3,000 realistic raw records
│   ├── step2_clean_data.py            # Clean, engineer features, cache analysis
│   ├── step3_load_mysql.py            # (Optional) Load into MySQL
│   ├── step4_analysis.py              # Print full BI report to console
│   ├── step5_visualizations.py        # Generate 9 Matplotlib/Seaborn charts
│   ├── step6_forecasting.py           # Linear Regression — 6-month forecast
│   └── step7_excel_report.py          # 8-sheet Excel workbook
│
├── data/
│   ├── raw/
│   │   └── sales_data_raw.csv         # 3,060 raw records with noise
│   └── cleaned/
│       ├── sales_data_cleaned.csv     # 3,000 clean records, 20 columns
│       ├── sales_forecast.csv         # 6-month forecast with 95% CI
│       └── analysis_results.pkl       # Pre-computed analysis tables
│
├── sql/
│   └── schema_and_queries.sql         # MySQL DDL + 10 analysis queries
│
├── reports/
│   ├── charts/                        # 10 PNG charts (150 dpi)
│   │   ├── 01_monthly_trend.png
│   │   ├── 02_region_performance.png
│   │   ├── 03_category_analysis.png
│   │   ├── 04_top_products.png
│   │   ├── 05_profit_heatmap.png
│   │   ├── 06_sales_rep.png
│   │   ├── 07_quarterly_sales.png
│   │   ├── 08_discount_scatter.png
│   │   ├── 09_yearly_growth.png
│   │   └── 10_sales_forecast.png
│   └── excel/
│       └── Smart_Sales_Insights_Report.xlsx   # 8-sheet formatted report
│
└── powerbi/
    └── PowerBI_Dashboard_Guide.md     # Complete setup + DAX measures
```

---

## ⚙️ Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure MySQL

Edit `config.py`:
```python
MYSQL_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "your_password",   # ← change this
    "database": "smart_sales_db",
}
```

---

## 🚀 Run the Full Pipeline

```bash
# Run everything (MySQL skipped by default)
python run_pipeline.py

# Include MySQL loading
python run_pipeline.py --mysql

# Run a single step only
python run_pipeline.py --step 5

# Run individual scripts directly
python scripts/step1_generate_data.py
python scripts/step2_clean_data.py
python scripts/step4_analysis.py
python scripts/step5_visualizations.py
python scripts/step6_forecasting.py
python scripts/step7_excel_report.py
```

---

## 📦 What Each Step Does

| Step | Script | Description |
|------|--------|-------------|
| 1 | `step1_generate_data.py` | Creates 3,000 sales records across 5 regions, 5 categories, 25 products, 150 customers, 10 reps. Adds missing values + duplicates for realism. |
| 2 | `step2_clean_data.py` | Drops duplicates, imputes missing values, parses dates, engineers 7 new feature columns, caches all analysis tables. |
| 3 | `step3_load_mysql.py` | Creates `smart_sales_db`, loads cleaned data into indexed `sales` table via SQLAlchemy. |
| 4 | `step4_analysis.py` | Prints 10 analysis sections: KPIs, monthly trend, region, category, top products, top customers, YoY growth, quarterly, sales rep, discount impact. |
| 5 | `step5_visualizations.py` | Generates 9 charts: line, bar, grouped bar, pie, heatmap, scatter with regression, waterfall. |
| 6 | `step6_forecasting.py` | Trains Linear Regression on 36 months, evaluates on 20% test split, predicts 6 months forward with 95% confidence intervals. |
| 7 | `step7_excel_report.py` | Builds an 8-sheet formatted Excel workbook with embedded charts, conditional formatting, auto-filter, and frozen panes. |

---

## 📊 Technologies

| Tool | Used For |
|------|----------|
| **Python 3.10+** | Core scripting |
| **Pandas** | Data manipulation, cleaning, aggregation |
| **NumPy** | Numerical operations |
| **Matplotlib** | All chart rendering |
| **Seaborn** | Heatmap, statistical charts |
| **Scikit-learn** | Linear Regression forecasting, evaluation |
| **Openpyxl** | Excel workbook creation, charts, styling |
| **MySQL** | Structured storage and SQL analysis |
| **SQLAlchemy** | Python ↔ MySQL ORM layer |
| **Power BI** | Interactive business dashboard |

---

## 📈 Sample Results (2022–2024 Data)

| KPI | Value |
|-----|-------|
| Total Sales | ~$17.7M |
| Total Profit | ~$8.3M |
| Avg Profit Margin | ~53% |
| Total Orders | ~2,950 |
| Top Category | Electronics (~35% share) |
| Best Region | West |

### 6-Month Forecast (Jan–Jun 2025)
| Period | Predicted Sales | Predicted Profit |
|--------|----------------|-----------------|
| 2025-01 | ~$408K | ~$201K |
| 2025-02 | ~$404K | ~$199K |
| 2025-03 | ~$400K | ~$197K |
| 2025-04 | ~$396K | ~$196K |
| 2025-05 | ~$392K | ~$194K |
| 2025-06 | ~$388K | ~$192K |
| **Total** | **~$2.39M** | **~$1.18M** |

---

## 💡 Extending the Project

- **New data**: Drop a new CSV in `data/raw/` and re-run `run_pipeline.py`
- **Real data**: Replace `step1_generate_data.py` with your own ETL script that reads from your ERP/CRM
- **More models**: Add `Prophet` or `ARIMA` in `step6_forecasting.py` for seasonal forecasting
- **Email reports**: Add `smtplib` to send the Excel report automatically after each pipeline run
- **Scheduling**: Use `cron` (Linux/Mac) or Task Scheduler (Windows) to run the pipeline daily

```bash
# cron example — run every Monday at 8am
0 8 * * 1 cd /path/to/smart_sales_project && python run_pipeline.py
```
