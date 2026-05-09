# Smart Sales Insights - Power BI Dashboard Guide

This guide explains how to build the Power BI dashboard from the project outputs.

## Files To Use

| File | Purpose |
|------|---------|
| `data/cleaned/sales_data_cleaned.csv` | Historical cleaned sales data |
| `data/cleaned/sales_forecast.csv` | 6-month forecast data |
| `powerbi/date_table.dax` | DAX date table |
| `powerbi/smart_sales_measures.dax` | Reusable BI measures |
| `powerbi/smart_sales_theme.json` | Importable Power BI theme |
| `powerbi/PowerBI_Build_Checklist.md` | Build and QA checklist |

## 1. Import Data

1. Open Power BI Desktop.
2. Select **Home > Get Data > Text/CSV**.
3. Import `data/cleaned/sales_data_cleaned.csv`.
4. Import `data/cleaned/sales_forecast.csv`.
5. Click **Transform Data**.

## 2. Power Query Type Setup

### `sales_data_cleaned`

| Column | Type |
|--------|------|
| `Order_Date` | Date |
| `Sales_Amount`, `Cost`, `Profit`, `Unit_Price` | Decimal Number |
| `Quantity`, `Year`, `Month`, `Quarter` | Whole Number |
| `Discount_%`, `Profit_Margin_%` | Decimal Number |
| `Order_ID`, `Customer_ID`, `Sales_Rep`, `Region`, `Category`, `Product` | Text |

### `sales_forecast`

| Column | Type |
|--------|------|
| `Period` | Text |
| `Predicted_Sales`, `Predicted_Profit` | Decimal Number |
| `Sales_Lower_95`, `Sales_Upper_95` | Decimal Number |
| `Profit_Lower_95`, `Profit_Upper_95` | Decimal Number |
| `Predicted_Margin_%` | Decimal Number |

Click **Close & Apply**.

## 3. Date Table

Create a new table and paste the content from:

```text
powerbi/date_table.dax
```

Then:

1. Right-click `DateTable`.
2. Select **Mark as date table**.
3. Choose `DateTable[Date]`.
4. Create relationship:
   - `DateTable[Date]` to `sales_data_cleaned[Order_Date]`
   - Relationship type: Many to One
   - Cross-filter direction: Single

## 4. Measures

Create a table called `_Measures`, then add the measures from:

```text
powerbi/smart_sales_measures.dax
```

Important measures include:

- `Total Sales`
- `Total Profit`
- `Profit Margin %`
- `Total Orders`
- `Unique Customers`
- `Repeat Customer Rate %`
- `YoY Sales Growth %`
- `Product Sales Rank`
- `Forecast Sales Total`
- `Forecast Profit Total`
- `Report Title`

## 5. Theme

Import the theme:

1. Go to **View > Themes > Browse for themes**.
2. Select `powerbi/smart_sales_theme.json`.

Color usage:

| Meaning | Color |
|---------|-------|
| Sales | Blue `#2563EB` |
| Profit | Green `#10B981` |
| Warning/Forecast | Amber `#F59E0B` |
| Negative/Alert | Red `#EF4444` |
| Text | Navy `#1E3A5F` |
| Background | Light slate `#F8FAFC` |

## 6. Dashboard Pages

### Page 1: Executive Overview

Recommended visuals:

- KPI Cards:
  - `Total Sales`
  - `Total Profit`
  - `Profit Margin %`
  - `Total Orders`
  - `Avg Order Value`
- Line chart:
  - X-axis: `DateTable[YearMonth]`
  - Values: `Total Sales`, `Total Profit`
- Donut chart:
  - Legend: `Category`
  - Values: `Total Sales`
- Bar chart:
  - Axis: `Region`
  - Values: `Total Sales`, `Total Profit`
- Slicers:
  - `DateTable[Year]`
  - `Region`
  - `Category`

### Page 2: Regional Deep Dive

Recommended visuals:

- Bar chart: Region by `Total Sales`
- Matrix: Region x Category with `Total Sales`
- Sales rep leaderboard filtered by region
- Cards: `Top Region`, `YoY Sales Growth %`

### Page 3: Product Performance

Recommended visuals:

- Horizontal bar: Top 15 Products by `Total Sales`
- Scatter plot:
  - X: `Total Sales`
  - Y: `Profit Margin %`
  - Size: `Total Units`
  - Details: `Product`
- Table:
  - Product
  - Category
  - Total Sales
  - Total Profit
  - Profit Margin %
  - Product Sales Rank

### Page 4: Customer and Sales Rep Analysis

Recommended visuals:

- Top customers table
- Sales rep leaderboard
- Customer count and repeat customer rate cards
- Category filters for customer behavior

### Page 5: Forecasting

Recommended visuals:

- Forecast line chart:
  - Axis: `sales_forecast[Period]`
  - Values: `Predicted_Sales`, `Predicted_Profit`
- Forecast table:
  - Period
  - Predicted Sales
  - Sales Lower 95
  - Sales Upper 95
  - Predicted Profit
  - Predicted Margin %
- KPI Cards:
  - `Forecast Sales Total`
  - `Forecast Profit Total`
  - `Forecast Margin %`

## 7. Publish

1. Save the file as `Smart_Sales_Insights_Dashboard.pbix`.
2. Select **File > Publish > Publish to Power BI**.
3. In Power BI Service, configure scheduled refresh if needed.

## 8. Refresh Workflow

When new data is available:

```bash
python run_pipeline.py
```

Then open Power BI Desktop and click **Refresh**.
