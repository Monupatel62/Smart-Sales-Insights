# Presentation Outline

## Slide 1: Title

Smart Sales Insights for Data Analytics  
Python, SQL, Excel, and Power BI

## Slide 2: Problem Statement

Businesses need a clear and repeatable way to understand sales performance, profitability, customer value, product performance, and future sales expectations.

## Slide 3: Project Objectives

- Clean and prepare sales data
- Generate business KPIs
- Analyze regions, categories, products, customers, and reps
- Forecast future sales and profit
- Create Excel and Power BI-ready reporting outputs

## Slide 4: Technology Stack

- Python: pipeline automation
- Pandas and NumPy: data processing
- Matplotlib and Seaborn: visualization
- Plotly and Streamlit: interactive localhost dashboard
- Scikit-learn: forecasting
- MySQL and SQLAlchemy: database layer
- Excel and Power BI: reporting

## Slide 5: Architecture

Raw Data -> Cleaning -> Analysis Cache -> Charts -> Forecast -> Excel Report -> Streamlit Dashboard -> Power BI

## Slide 6: Data Cleaning

- Removed duplicate rows
- Filled missing region with mode
- Filled missing sales representative as `Unassigned`
- Filled missing discount as `0`
- Parsed order dates
- Added date and KPI features

## Slide 7: Key KPIs

- Total Sales: about $17.95M
- Total Profit: about $8.60M
- Orders: 3,000
- Customers: 150
- Top Category: Electronics
- Top Region: South

## Slide 8: Business Analysis

- Region-wise performance
- Category-wise revenue and profit
- Top products by revenue
- Top customers by lifetime value
- Sales rep leaderboard
- Discount impact analysis

## Slide 9: Advanced Insights

- Customer segmentation into low, medium, and high value groups
- Product profitability signals
- Best and weakest sales months
- Repeat customer rate

## Slide 10: Forecasting

- Monthly sales and profit aggregation
- Train/test split
- Model comparison: Linear Regression, Polynomial Regression, Random Forest, Moving Average
- 6-month forecast from January 2025 to June 2025

## Slide 11: Outputs

- Cleaned CSV
- Forecast CSV
- 10 chart PNG files
- 8-sheet Excel report
- Localhost Streamlit dashboard
- SQL schema and queries
- Power BI dashboard guide
- Power BI DAX measures and theme files

## Slide 12: New Data and Validation

- Replace `data/raw/sales_data_raw.csv` for updated data
- Run `python run_pipeline.py --use-existing-data`
- Regenerate analytics, charts, forecast, and Excel report
- Run validation with `python run_pipeline.py --step 8`

## Slide 13: Future Scope

- Create final `.pbix` Power BI dashboard
- Add real ERP/CRM ingestion
- Add automated scheduled refresh
- Add advanced time-series models
- Add pipeline tests and CI
