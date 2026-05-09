# Final Submission Checklist

Use this checklist before submitting or presenting the Smart Sales Insights project.

## Code and Pipeline

- [ ] Run `pip install -r requirements.txt`
- [ ] Run `python run_pipeline.py`
- [ ] Confirm Step 8 validation passes
- [ ] Optional: run `streamlit run app.py` for localhost dashboard
- [ ] Optional: test new data mode with `python run_pipeline.py --use-existing-data`
- [ ] Confirm MySQL credentials are updated if using `--mysql`
- [ ] Confirm `git status` is clean

## Required Files

- [ ] `README.md`
- [ ] `PROJECT_REPORT.md`
- [ ] `requirements.txt`
- [ ] `run_pipeline.py`
- [ ] `config.py`
- [ ] `scripts/`
- [ ] `data/cleaned/sales_data_cleaned.csv`
- [ ] `data/cleaned/sales_forecast.csv`
- [ ] `reports/charts/`
- [ ] `reports/excel/Smart_Sales_Insights_Report.xlsx`
- [ ] `reports/presentation/Smart_Sales_Insights_Presentation.pptx`
- [ ] `reports/presentation/previews/`
- [ ] `sql/schema_and_queries.sql`
- [ ] `powerbi/PowerBI_Dashboard_Guide.md`
- [ ] `powerbi/smart_sales_measures.dax`
- [ ] `powerbi/date_table.dax`
- [ ] `powerbi/smart_sales_theme.json`
- [ ] `powerbi/PowerBI_Build_Checklist.md`

## Output Review

- [ ] Cleaned dataset has 3,000 rows
- [ ] Forecast file has 6 months
- [ ] All 10 charts are generated
- [ ] Excel workbook opens correctly
- [ ] Excel workbook has 8 sheets
- [ ] Streamlit dashboard opens and filters work
- [ ] Power BI guide includes data import, DAX, pages, and theme
- [ ] Power BI theme JSON is valid
- [ ] DAX files are included for dashboard build
- [ ] Presentation deck opens correctly
- [ ] Presentation previews are readable
- [ ] Localhost dashboard opens at `http://localhost:8501`

## Presentation Readiness

- [ ] Explain the problem statement clearly
- [ ] Explain the pipeline flow from raw data to report
- [ ] Show key KPIs and business insights
- [ ] Explain data cleaning steps
- [ ] Explain customer segmentation
- [ ] Explain forecasting model comparison
- [ ] Mention project limitations and future scope
