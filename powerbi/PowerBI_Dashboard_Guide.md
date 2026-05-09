# Smart Sales Insights — Power BI Dashboard Guide

## Data Import

1. Open **Power BI Desktop**
2. **Home → Get Data → Text/CSV**
3. Import `data/cleaned/sales_data_cleaned.csv`
4. Import `data/cleaned/sales_forecast.csv`
5. Click **Transform Data**

### Power Query — sales_data_cleaned
| Column | Action |
|--------|--------|
| Order_Date | Change type → Date |
| Sales_Amount, Cost, Profit, Unit_Price | Change type → Decimal Number |
| Quantity, Year, Month, Quarter | Change type → Whole Number |
| Discount_% | Change type → Decimal Number |

### Power Query — sales_forecast
| Column | Action |
|--------|--------|
| Predicted_Sales, Predicted_Profit | Change type → Decimal Number |
| Period | Change type → Text |

Click **Close & Apply**.

---

## Date Table (DAX)

In the Model view, create a new table:

```dax
DateTable =
ADDCOLUMNS(
    CALENDAR(DATE(2022, 1, 1), DATE(2025, 12, 31)),
    "Year",        YEAR([Date]),
    "Month",       MONTH([Date]),
    "MonthName",   FORMAT([Date], "MMM"),
    "Quarter",     QUARTER([Date]),
    "QtrLabel",    "Q" & QUARTER([Date]),
    "YearMonth",   FORMAT([Date], "YYYY-MM"),
    "YearQuarter", FORMAT([Date], "YYYY") & "-Q" & QUARTER([Date]),
    "WeekNum",     WEEKNUM([Date]),
    "IsWeekend",   IF(WEEKDAY([Date], 2) >= 6, TRUE, FALSE)
)
```

- Right-click DateTable → **Mark as Date Table** → Date column = `Date`
- Create relationship: `DateTable[Date]` → `sales_data_cleaned[Order_Date]` (Many to One)

---

## DAX Measures

Create a new table called `_Measures` and add all measures there.

```dax
-- ── Core KPIs ──────────────────────────────────────────────────────────
Total Sales =
SUM(sales_data_cleaned[Sales_Amount])

Total Profit =
SUM(sales_data_cleaned[Profit])

Total Cost =
SUM(sales_data_cleaned[Cost])

Total Orders =
DISTINCTCOUNT(sales_data_cleaned[Order_ID])

Unique Customers =
DISTINCTCOUNT(sales_data_cleaned[Customer_ID])

Total Units =
SUM(sales_data_cleaned[Quantity])

Avg Order Value =
DIVIDE([Total Sales], [Total Orders], 0)

Profit Margin % =
DIVIDE([Total Profit], [Total Sales], 0)

-- ── Growth Measures ────────────────────────────────────────────────────
YoY Sales Growth % =
VAR CurYearSales =
    CALCULATE([Total Sales],
        YEAR(MAX(sales_data_cleaned[Order_Date])) = SELECTEDVALUE(DateTable[Year]))
VAR PriorYearSales =
    CALCULATE([Total Sales],
        DATEADD(DateTable[Date], -1, YEAR))
RETURN
    DIVIDE(CurYearSales - PriorYearSales, PriorYearSales, BLANK())

MoM Sales Growth % =
VAR CurMonthSales  = [Total Sales]
VAR PriorMonthSales =
    CALCULATE([Total Sales],
        DATEADD(DateTable[Date], -1, MONTH))
RETURN
    DIVIDE(CurMonthSales - PriorMonthSales, PriorMonthSales, BLANK())

QoQ Sales Growth % =
VAR CurQtrSales =
    CALCULATE([Total Sales],
        DATESQTD(DateTable[Date]))
VAR PriorQtrSales =
    CALCULATE([Total Sales],
        DATEADD(DATESQTD(DateTable[Date]), -1, QUARTER))
RETURN
    DIVIDE(CurQtrSales - PriorQtrSales, PriorQtrSales, BLANK())

-- ── Running Totals ─────────────────────────────────────────────────────
Cumulative Sales =
CALCULATE(
    [Total Sales],
    FILTER(
        ALLSELECTED(DateTable[Date]),
        DateTable[Date] <= MAX(DateTable[Date])
    )
)

-- ── Rankings ───────────────────────────────────────────────────────────
Product Sales Rank =
RANKX(
    ALLSELECTED(sales_data_cleaned[Product]),
    [Total Sales],
    ,
    DESC,
    Dense
)

Region Sales Rank =
RANKX(
    ALLSELECTED(sales_data_cleaned[Region]),
    [Total Sales],
    ,
    DESC,
    Dense
)

-- ── Dynamic Title ──────────────────────────────────────────────────────
Report Title =
VAR SelYear   = SELECTEDVALUE(DateTable[Year], "All Years")
VAR SelRegion = SELECTEDVALUE(sales_data_cleaned[Region], "All Regions")
RETURN
    "Sales Report — " & SelYear & " | " & SelRegion
```

---

## Dashboard Pages

### Page 1: Executive Overview (1280 × 720)

**Top Row — KPI Cards** (5 cards, equal width)
| Card | Measure | Format |
|------|---------|--------|
| Total Sales | `[Total Sales]` | $#,0 |
| Total Profit | `[Total Profit]` | $#,0 |
| Profit Margin | `[Profit Margin %]` | 0.0% |
| Total Orders | `[Total Orders]` | #,0 |
| Avg Order Value | `[Avg Order Value]` | $#,0 |

**Middle Row**
- Line Chart (60% width): Monthly Sales & Profit Trend
  - X-axis: DateTable[YearMonth]
  - Values: `[Total Sales]`, `[Total Profit]`
- Donut Chart (40% width): Sales by Category
  - Legend: Category
  - Values: `[Total Sales]`

**Bottom Row**
- Clustered Bar (50%): Region-wise Sales & Profit
  - Y-axis: Region, X-axis: `[Total Sales]`, `[Total Profit]`
- Table (50%): Top 5 Products
  - Columns: Product, `[Total Sales]`, `[Profit Margin %]`, `[Product Sales Rank]`

**Slicers** (Right panel, vertical)
- Year (Dropdown)
- Region (Multi-select list)
- Category (Multi-select list)

---

### Page 2: Regional Deep Dive

- **Filled Map**: Bubble = `[Total Sales]`, Color = `[Profit Margin %]`
- **Matrix**: Rows=Region, Columns=Category, Values=`[Total Sales]`
  - Enable conditional formatting → Data bars
- **Waterfall Chart**: Region contribution to total sales
- **Bar Chart**: Sales Rep performance filtered by selected Region
- **Card Row**: Top Region, Top Category in Region, YoY Growth %

---

### Page 3: Product Performance

- **Horizontal Bar** (sorted desc): Top 15 Products by `[Total Sales]`
- **Scatter Plot**: X=`[Total Sales]`, Y=`[Profit Margin %]`, Size=`[Total Units]`
  - Details: Product
- **Tree Map**: Category → Product hierarchy, size=`[Total Sales]`
- **Table**: Product | Category | Units | Sales | Profit | Margin | Rank
  - Add conditional formatting color scale on Profit Margin column

---

### Page 4: Sales Trends & Forecasting

- **Line + Clustered Column** combo:
  - Column: `[Total Sales]` (historical)
  - Line: Forecast Predicted_Sales (from forecast table)
  - X-axis: Period/YearMonth
- **Area Chart**: Cumulative Sales by month
- **Waterfall**: Monthly profit ups/downs
- **Forecast Table**: Period | Pred Sales | 95% CI | Pred Profit | Margin
- **KPI Cards**: 6-Month Forecast Total, Expected Profit, Predicted Margin

---

## Theme Colors

```json
{
  "name": "Smart Sales Theme",
  "dataColors": [
    "#2563EB", "#10B981", "#F59E0B", "#EF4444",
    "#8B5CF6", "#06B6D4", "#F97316", "#84CC16"
  ],
  "background": "#F8FAFC",
  "foreground": "#1E3A5F",
  "tableAccent": "#2563EB",
  "visualStyles": {}
}
```

Save as `smart_sales_theme.json` and import via **View → Themes → Browse for themes**.

---

## Publish & Share

1. **File → Publish → Publish to Power BI** (requires Power BI account)
2. In Power BI Service:
   - **Workspace → Settings → Scheduled Refresh** — set daily refresh
   - **Share** the dashboard with stakeholders
   - Create a **Dashboard** by pinning visuals from the report
   - **Embed** → SharePoint or Teams integration

## Refresh Workflow (when new data arrives)

```bash
# 1. Drop new CSV into data/raw/
# 2. Re-run the pipeline
python run_pipeline.py

# 3. In Power BI Desktop: Home → Refresh
# 4. Re-publish
```
