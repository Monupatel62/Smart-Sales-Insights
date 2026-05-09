# Smart Sales Insights for Data Analytics

End-to-end sales analytics project using Python, SQL, Excel, and Power BI. The project generates realistic sales data, cleans it, builds analysis tables, creates charts, forecasts future performance, and exports a formatted Excel report.

## Project Highlights

- 3,000 cleaned sales records across 2022-2024.
- Automated 7-step Python pipeline.
- Business KPIs, regional/category/product/customer analysis.
- Customer segmentation and product profitability signals.
- 10 chart outputs generated with Matplotlib and Seaborn.
- 6-month sales and profit forecast using Scikit-learn.
- Formatted multi-sheet Excel report.
- Optional MySQL schema plus Power BI guide, DAX measures, and importable theme.

## Folder Structure

```text
smart_sales_project/
├── config.py
├── run_pipeline.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── scripts/
│   ├── step1_generate_data.py
│   ├── step2_clean_data.py
│   ├── step3_load_mysql.py
│   ├── step4_analysis.py
│   ├── step5_visualizations.py
│   ├── step6_forecasting.py
│   └── step7_excel_report.py
├── data/
│   ├── raw/
│   └── cleaned/
├── reports/
│   ├── charts/
│   └── excel/
├── sql/
└── powerbi/
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Optional MySQL setup:

```python
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_password",
    "database": "smart_sales_db",
}
```

## How To Run

Run the complete pipeline without MySQL:

```bash
python run_pipeline.py
```

Run the pipeline with your own existing raw CSV:

```bash
python run_pipeline.py --use-existing-data
```

This skips Step 1 and uses:

```text
data/raw/sales_data_raw.csv
```

Run with optional MySQL loading:

```bash
python run_pipeline.py --mysql
```

Run a single step:

```bash
python run_pipeline.py --step 5
```

## Pipeline Steps

| Step | Script | Purpose |
|------|--------|---------|
| 1 | `step1_generate_data.py` | Generates raw sales data with missing values and duplicates. |
| 2 | `step2_clean_data.py` | Cleans data, engineers features, and caches analysis tables. |
| 3 | `step3_load_mysql.py` | Optionally loads cleaned data into MySQL. |
| 4 | `step4_analysis.py` | Prints the BI analysis report. |
| 5 | `step5_visualizations.py` | Generates chart images. |
| 6 | `step6_forecasting.py` | Compares forecasting models and creates a 6-month forecast. |
| 7 | `step7_excel_report.py` | Builds the Excel dashboard/report workbook. |

## Current Results

| KPI | Value |
|-----|-------|
| Cleaned Records | 3,000 |
| Date Range | 2022-01-01 to 2024-12-31 |
| Total Sales | $17,946,365.73 |
| Total Profit | $8,598,917.20 |
| Total Orders | 3,000 |
| Unique Customers | 150 |
| Top Category | Electronics |
| Top Region | South |

## Outputs

| Output | Path |
|--------|------|
| Raw data | `data/raw/sales_data_raw.csv` |
| Cleaned data | `data/cleaned/sales_data_cleaned.csv` |
| Forecast data | `data/cleaned/sales_forecast.csv` |
| Analysis cache | `data/cleaned/analysis_results.pkl` |
| Charts | `reports/charts/` |
| Excel report | `reports/excel/Smart_Sales_Insights_Report.xlsx` |
| Presentation deck | `reports/presentation/Smart_Sales_Insights_Presentation.pptx` |
| Presentation previews | `reports/presentation/previews/` |
| SQL schema/queries | `sql/schema_and_queries.sql` |
| Power BI guide | `powerbi/PowerBI_Dashboard_Guide.md` |
| Power BI DAX measures | `powerbi/smart_sales_measures.dax` |
| Power BI date table | `powerbi/date_table.dax` |
| Power BI theme | `powerbi/smart_sales_theme.json` |
| Validation step | `scripts/step8_validate_outputs.py` |
| Submission docs | `docs/` |

## Chart Outputs

1. Monthly Sales and Profit Trend
2. Region Performance
3. Category Analysis
4. Top Products
5. Profit Margin Heatmap
6. Sales Representative Performance
7. Quarterly Sales
8. Discount vs Profit Margin
9. Year-over-Year Growth
10. Sales and Profit Forecast

## Forecasting

The forecasting step aggregates monthly sales and profit, then compares:

- Linear Regression
- Polynomial Regression
- Random Forest Regressor
- 6-Month Moving Average baseline

The final forecast CSV uses the Linear Regression forecast and includes predicted sales, predicted profit, margins, and 95% confidence interval columns.

## Business Questions Answered

- Which region produces the highest sales?
- Which category and products generate the most revenue?
- Which customers have the highest lifetime value?
- Which sales representatives perform best?
- How does discounting affect order value and profit margin?
- Which customer segments contribute most revenue?
- Which products have strong sales but weaker margins?
- What are the expected sales and profit for the next 6 months?

## Validation

The pipeline includes a final validation step:

```bash
python run_pipeline.py --step 8
```

This checks the generated CSV files, analysis cache, chart files, Excel workbook sheets, forecast horizon, and key business totals.

## Localhost Dashboard

Run the interactive Streamlit dashboard:

```bash
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

Use this dashboard to explore KPIs, filters, trends, regions, categories, top products, customers, discount impact, and forecast results.

## Submission Support

The `docs/` folder includes:

- `FINAL_SUBMISSION_CHECKLIST.md`
- `PRESENTATION_OUTLINE.md`
- `VIVA_QUESTIONS.md`

## Future Scope

- Build and attach a final Power BI `.pbix` dashboard using the provided DAX and theme files.
- Add automated tests for pipeline steps.
- Add real ERP/CRM data ingestion.
- Add scheduled report generation.
- Add advanced forecasting models such as ARIMA or Prophet.
