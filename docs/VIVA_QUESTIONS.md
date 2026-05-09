# Viva Questions and Suggested Answers

## 1. What is the purpose of this project?

The purpose is to build an end-to-end sales analytics pipeline that converts raw sales transactions into cleaned data, business insights, charts, forecasts, SQL queries, and an Excel report.

## 2. Which technologies are used?

Python, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, OpenPyXL, MySQL, SQLAlchemy, Excel, and Power BI.

## 3. Why did you generate synthetic data?

Synthetic data allows the project to demonstrate a realistic analytics workflow without exposing confidential business data. The generated dataset includes realistic noise such as missing values and duplicates.

## 4. What cleaning steps are performed?

The project removes duplicate rows, imputes missing region values, fills missing sales representatives as `Unassigned`, fills missing discounts with zero, validates dates, removes invalid sales rows, and creates date/KPI features.

## 5. What are the main KPIs?

The main KPIs are total sales, total profit, total cost, total orders, unique customers, repeat customers, average order value, average profit margin, average discount, and total units sold.

## 6. What is customer segmentation?

Customer segmentation groups customers based on lifetime sales value. This project divides customers into low-value, medium-value, and high-value groups so the business can focus retention and marketing strategies.

## 7. What is product profitability analysis?

It identifies products that have high sales but lower margins, and products that have lower sales but high margins. This helps with pricing, promotion, and product strategy.

## 8. Which forecasting models are compared?

Linear Regression, Polynomial Regression, Random Forest Regressor, and a 6-month Moving Average baseline are compared on holdout months.

## 9. Why is Linear Regression used for the final forecast?

Linear Regression is simple, interpretable, fast, and easy to explain in a business presentation. The project also compares it with other models to show model evaluation awareness.

## 10. What are the limitations of this project?

The dataset is synthetic, the forecast is based on only 36 historical months, and the current model does not deeply handle seasonality or external factors such as holidays, promotions, or market conditions.

## 11. How can this project be improved?

It can be improved by using real ERP/CRM data, adding advanced forecasting models, creating a final Power BI `.pbix` dashboard, adding automated testing, and scheduling report refreshes.

## 12. What makes this project end-to-end?

It covers the full workflow: data generation, cleaning, feature engineering, analysis, visualization, forecasting, Excel reporting, SQL support, Power BI guidance, and validation.

## 13. How can a user analyze new data?

The user can replace `data/raw/sales_data_raw.csv` with a CSV that has the required columns and run `python run_pipeline.py --use-existing-data`. This skips synthetic data generation and rebuilds the analytics outputs from the existing raw file.

## 14. How can the dashboard be opened in a browser?

The project includes a Streamlit dashboard. Run `streamlit run app.py`, then open `http://localhost:8501` in a browser.

## 15. What should be done if the Excel report step fails with a permission error?

This usually means the Excel workbook is already open. Close the workbook or the File Explorer preview pane, then rerun `python run_pipeline.py --step 7` or the full pipeline.
