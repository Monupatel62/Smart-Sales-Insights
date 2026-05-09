# Power BI Build Checklist

Use this checklist while building the `.pbix` dashboard in Power BI Desktop.

## 1. Import Data

- [ ] Import `data/cleaned/sales_data_cleaned.csv`
- [ ] Import `data/cleaned/sales_forecast.csv`
- [ ] Confirm `Order_Date` is a Date column
- [ ] Confirm numeric columns are Decimal Number or Whole Number
- [ ] Confirm `Period` in forecast table is Text

## 2. Model Setup

- [ ] Create `DateTable` using `powerbi/date_table.dax`
- [ ] Mark `DateTable[Date]` as the date table
- [ ] Relate `DateTable[Date]` to `sales_data_cleaned[Order_Date]`
- [ ] Create `_Measures` table
- [ ] Add measures from `powerbi/smart_sales_measures.dax`

## 3. Theme

- [ ] Import `powerbi/smart_sales_theme.json`
- [ ] Use page background `#F8FAFC`
- [ ] Use navy text `#1E3A5F`
- [ ] Use blue for sales and green for profit

## 4. Pages

- [ ] Executive Overview
- [ ] Regional Deep Dive
- [ ] Product Performance
- [ ] Customer and Sales Rep Analysis
- [ ] Forecasting

## 5. Final QA

- [ ] Slicers work across pages
- [ ] Cards match Python/Excel totals
- [ ] Charts have readable labels
- [ ] Forecast page shows Jan 2025 to Jun 2025
- [ ] Dashboard title uses `[Report Title]`
- [ ] File saved as `Smart_Sales_Insights_Dashboard.pbix`
