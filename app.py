"""
Streamlit dashboard for Smart Sales Insights.

Run:
    streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
CLEANED_PATH = BASE_DIR / "data" / "cleaned" / "sales_data_cleaned.csv"
FORECAST_PATH = BASE_DIR / "data" / "cleaned" / "sales_forecast.csv"
EXCEL_PATH = BASE_DIR / "reports" / "excel" / "Smart_Sales_Insights_Report.xlsx"


st.set_page_config(
    page_title="Smart Sales Insights",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data():
    if not CLEANED_PATH.exists():
        st.error("Cleaned data not found. Run `python run_pipeline.py` first.")
        st.stop()

    df = pd.read_csv(CLEANED_PATH, parse_dates=["Order_Date"])
    forecast = pd.DataFrame()
    if FORECAST_PATH.exists():
        forecast = pd.read_csv(FORECAST_PATH)
    return df, forecast


def money(value):
    return f"${value:,.0f}"


df, forecast_df = load_data()

st.title("Smart Sales Insights")
st.caption("Interactive dashboard powered by the generated pipeline outputs.")

with st.sidebar:
    st.header("Filters")
    years = sorted(df["Year"].dropna().unique().tolist())
    regions = sorted(df["Region"].dropna().unique().tolist())
    categories = sorted(df["Category"].dropna().unique().tolist())

    selected_years = st.multiselect("Year", years, default=years)
    selected_regions = st.multiselect("Region", regions, default=regions)
    selected_categories = st.multiselect("Category", categories, default=categories)

    st.divider()
    st.caption("Refresh data by running:")
    st.code("python run_pipeline.py", language="bash")
    st.caption("Use existing raw CSV:")
    st.code("python run_pipeline.py --use-existing-data", language="bash")

filtered = df[
    df["Year"].isin(selected_years)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
].copy()

if filtered.empty:
    st.warning("No rows match the selected filters.")
    st.stop()

total_sales = filtered["Sales_Amount"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order_ID"].nunique()
unique_customers = filtered["Customer_ID"].nunique()
avg_margin = (filtered["Profit"].sum() / filtered["Sales_Amount"].sum() * 100) if total_sales else 0
avg_order_value = total_sales / total_orders if total_orders else 0

kpi_cols = st.columns(5)
kpi_cols[0].metric("Total Sales", money(total_sales))
kpi_cols[1].metric("Total Profit", money(total_profit))
kpi_cols[2].metric("Orders", f"{total_orders:,}")
kpi_cols[3].metric("Customers", f"{unique_customers:,}")
kpi_cols[4].metric("Profit Margin", f"{avg_margin:.1f}%")

st.divider()

trend = (
    filtered.groupby("YearMonth", as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"), Orders=("Order_ID", "count"))
    .sort_values("YearMonth")
)

region = (
    filtered.groupby("Region", as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"), Orders=("Order_ID", "count"))
    .sort_values("Sales", ascending=False)
)

category = (
    filtered.groupby("Category", as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"), Units=("Quantity", "sum"))
    .sort_values("Sales", ascending=False)
)

left, right = st.columns((1.35, 1))
with left:
    st.subheader("Monthly Sales and Profit")
    fig = px.line(
        trend,
        x="YearMonth",
        y=["Sales", "Profit"],
        markers=True,
        color_discrete_sequence=["#2563EB", "#10B981"],
    )
    fig.update_layout(height=420, legend_title_text="", xaxis_title="", yaxis_title="USD")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Region Performance")
    fig = px.bar(
        region,
        x="Sales",
        y="Region",
        orientation="h",
        color="Region",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(height=420, showlegend=False, xaxis_title="Sales", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns((1, 1))
with left:
    st.subheader("Category Sales")
    fig = px.bar(
        category,
        x="Category",
        y=["Sales", "Profit"],
        barmode="group",
        color_discrete_sequence=["#2563EB", "#10B981"],
    )
    fig.update_layout(height=420, legend_title_text="", xaxis_title="", yaxis_title="USD")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Discount vs Profit Margin")
    sample = filtered.sample(min(1000, len(filtered)), random_state=42)
    fig = px.scatter(
        sample,
        x="Discount_%",
        y="Profit_Margin_%",
        color="Category",
        size="Sales_Amount",
        hover_data=["Product", "Region", "Sales_Rep"],
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_layout(height=420, xaxis_title="Discount %", yaxis_title="Profit Margin %")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Top Products and Customers")
prod_col, cust_col = st.columns(2)

top_products = (
    filtered.groupby(["Product", "Category"], as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"), Units=("Quantity", "sum"))
    .sort_values("Sales", ascending=False)
    .head(15)
)
top_customers = (
    filtered.groupby("Customer_ID", as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"), Orders=("Order_ID", "count"))
    .sort_values("Sales", ascending=False)
    .head(15)
)

with prod_col:
    st.dataframe(
        top_products,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(format="$%.0f"),
            "Profit": st.column_config.NumberColumn(format="$%.0f"),
        },
    )

with cust_col:
    st.dataframe(
        top_customers,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(format="$%.0f"),
            "Profit": st.column_config.NumberColumn(format="$%.0f"),
        },
    )

st.subheader("Forecast")
if forecast_df.empty:
    st.info("Forecast file not found. Run Step 6 or the full pipeline.")
else:
    f1, f2 = st.columns((1.3, 1))
    with f1:
        fig = px.line(
            forecast_df,
            x="Period",
            y=["Predicted_Sales", "Predicted_Profit"],
            markers=True,
            color_discrete_sequence=["#F59E0B", "#10B981"],
        )
        fig.update_layout(height=380, legend_title_text="", xaxis_title="", yaxis_title="USD")
        st.plotly_chart(fig, use_container_width=True)
    with f2:
        st.metric("Forecast Sales Total", money(forecast_df["Predicted_Sales"].sum()))
        st.metric("Forecast Profit Total", money(forecast_df["Predicted_Profit"].sum()))
        margin = forecast_df["Predicted_Profit"].sum() / forecast_df["Predicted_Sales"].sum() * 100
        st.metric("Forecast Margin", f"{margin:.1f}%")
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)

st.divider()
if EXCEL_PATH.exists():
    with open(EXCEL_PATH, "rb") as f:
        st.download_button(
            "Download Excel Report",
            data=f,
            file_name="Smart_Sales_Insights_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

