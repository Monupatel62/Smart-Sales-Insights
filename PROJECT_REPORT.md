# Smart Sales Insights - Project Report

## 1. Problem Statement

Businesses need a clear view of sales performance across regions, categories, products, customers, and sales representatives. This project builds an end-to-end analytics pipeline that converts raw sales transactions into cleaned data, business insights, charts, forecasts, SQL analysis queries, an Excel dashboard report, and an interactive localhost dashboard.

## 2. Objectives

- Generate and clean realistic sales data for 2022-2024.
- Build reusable analysis tables for KPIs, trends, regions, categories, products, customers, and sales reps.
- Create visual reports using Python charts and Excel.
- Forecast sales and profit for the next 6 months.
- Provide a Streamlit dashboard for browser-based exploration.
- Provide optional MySQL schema and Power BI dashboard guidance.

## 3. Technology Stack

| Area | Tools |
|------|-------|
| Data processing | Python, Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Forecasting | Scikit-learn |
| Reporting | OpenPyXL, Excel, Streamlit |
| Database | MySQL, SQLAlchemy |
| BI dashboard | Power BI |

## 4. Pipeline Workflow

1. `scripts/step1_generate_data.py` creates raw sales data with realistic noise.
2. `scripts/step2_clean_data.py` removes duplicates, fills missing values, creates date/KPI features, segments customers, flags product profitability signals, and saves analysis tables.
3. `scripts/step3_load_mysql.py` optionally loads cleaned data into MySQL.
4. `scripts/step4_analysis.py` prints business analysis to the console.
5. `scripts/step5_visualizations.py` generates chart images.
6. `scripts/step6_forecasting.py` compares forecasting models and builds a regression forecast.
7. `scripts/step7_excel_report.py` creates the formatted Excel report.
8. `scripts/step8_validate_outputs.py` validates the generated outputs.

For real or updated data, the user can replace `data/raw/sales_data_raw.csv` and run `python run_pipeline.py --use-existing-data`. This skips synthetic data generation and rebuilds the outputs from the existing raw CSV.

## 5. Key Outputs

- Cleaned dataset: `data/cleaned/sales_data_cleaned.csv`
- Forecast dataset: `data/cleaned/sales_forecast.csv`
- Charts: `reports/charts/`
- Excel report: `reports/excel/Smart_Sales_Insights_Report.xlsx`
- Localhost dashboard: `app.py`
- SQL schema and queries: `sql/schema_and_queries.sql`
- Power BI guide: `powerbi/PowerBI_Dashboard_Guide.md`
- Power BI support files: `powerbi/smart_sales_measures.dax`, `powerbi/date_table.dax`, `powerbi/smart_sales_theme.json`

## 6. Current Business Highlights

- Total cleaned records: 3,000
- Historical period: January 2022 to December 2024
- Total sales: about $17.95M
- Total profit: about $8.60M
- Top category: Electronics
- Strongest region in current data: South

## 7. Forecasting Approach

The project aggregates monthly sales and profit, compares Linear Regression, Polynomial Regression, Random Forest, and a 6-month Moving Average baseline on a time-based train/test split, then predicts the next 6 months with Linear Regression. The forecast output includes predicted sales, predicted profit, margin, and confidence interval columns.

## 8. Future Improvements

- Add automated tests for each pipeline step.
- Create a final Power BI `.pbix` dashboard file using the prepared DAX and theme assets.
- Add scheduled refresh or automated email delivery for reports.
- Add real ERP/CRM data ingestion.
- Add advanced forecasting models such as ARIMA or Prophet.
