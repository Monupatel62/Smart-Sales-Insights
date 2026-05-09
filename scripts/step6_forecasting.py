"""
scripts/step6_forecasting.py
=============================
Compares multiple monthly forecasting models and creates a 6-month
Linear Regression forecast for sales and profit.

Outputs:
  - data/cleaned/sales_forecast.csv
  - reports/charts/10_sales_forecast.png

Run:
    python scripts/step6_forecasting.py
"""

import os
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
warnings.filterwarnings("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from config import AMBER, BLUE, CHARTS_DIR, DATA_CLEANED, DATA_FORECAST, FORECAST_MONTHS, GREEN, RED

os.makedirs(CHARTS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DATA_FORECAST), exist_ok=True)

df = pd.read_csv(DATA_CLEANED, parse_dates=["Order_Date"])

print("=" * 72)
print("  STEP 6 - Sales Forecasting and Model Comparison")
print("=" * 72)

monthly = (
    df.groupby("YearMonth", as_index=False)
    .agg(Sales=("Sales_Amount", "sum"), Profit=("Profit", "sum"))
    .sort_values("YearMonth")
    .reset_index(drop=True)
)
monthly["Period_Num"] = np.arange(len(monthly))

print(f"\n  Historical months  : {len(monthly)}")
print(f"  Date range         : {monthly['YearMonth'].iloc[0]} to {monthly['YearMonth'].iloc[-1]}")

split = int(len(monthly) * 0.80)
train = monthly.iloc[:split]
test = monthly.iloc[split:]

X_train = train[["Period_Num"]]
X_test = test[["Period_Num"]]
y_train_s = train["Sales"]
y_test_s = test["Sales"]
y_train_p = train["Profit"]
y_test_p = test["Profit"]


def model_metrics(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    return mae, rmse, r2, mape


def compare_models(label, y_train, y_test):
    candidates = {
        "Linear Regression": LinearRegression(),
        "Polynomial Regression (Degree 2)": make_pipeline(
            PolynomialFeatures(degree=2, include_bias=False),
            LinearRegression(),
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_depth=4,
            random_state=42,
        ),
    }

    rows = []
    fitted = {}
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        mae, rmse, r2, mape = model_metrics(y_test, pred)
        rows.append({
            "Target": label,
            "Model": name,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "MAPE_%": mape,
        })
        fitted[name] = model

    moving_avg_pred = np.repeat(y_train.tail(6).mean(), len(y_test))
    mae, rmse, r2, mape = model_metrics(y_test, moving_avg_pred)
    rows.append({
        "Target": label,
        "Model": "6-Month Moving Average",
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "MAPE_%": mape,
    })

    return pd.DataFrame(rows), fitted["Linear Regression"]


sales_cmp, sales_model = compare_models("Sales", y_train_s, y_test_s)
profit_cmp, profit_model = compare_models("Profit", y_train_p, y_test_p)
model_comparison = pd.concat([sales_cmp, profit_cmp], ignore_index=True)

print("\n  Model comparison on holdout months")
display_cmp = model_comparison.copy()
display_cmp["MAE"] = display_cmp["MAE"].map("${:,.0f}".format)
display_cmp["RMSE"] = display_cmp["RMSE"].map("${:,.0f}".format)
display_cmp["R2"] = display_cmp["R2"].map("{:.4f}".format)
display_cmp["MAPE_%"] = display_cmp["MAPE_%"].map("{:.2f}%".format)
print(display_cmp.to_string(index=False))

y_pred_s = sales_model.predict(X_test)
y_pred_p = profit_model.predict(X_test)


def eval_report(name, y_true, y_pred, model):
    mae, rmse, r2, mape = model_metrics(y_true, y_pred)
    print(f"\n  {name} Linear Regression Model")
    print("  " + "-" * 48)
    print(f"    R2 Score          : {r2:.4f}")
    print(f"    MAE               : ${mae:>12,.2f}")
    print(f"    RMSE              : ${rmse:>12,.2f}")
    print(f"    MAPE              : {mape:.2f}%")
    print(f"    Slope ($/month)   : ${model.coef_[0]:>12,.2f}")
    print(f"    Intercept         : ${model.intercept_:>12,.2f}")


eval_report("Sales", y_test_s, y_pred_s, sales_model)
eval_report("Profit", y_test_p, y_pred_p, profit_model)

last_period = int(monthly["Period_Num"].max())
future_nums = np.arange(last_period + 1, last_period + FORECAST_MONTHS + 1).reshape(-1, 1)

last_date = pd.to_datetime(monthly["YearMonth"].iloc[-1] + "-01")
future_labels = [
    (last_date + pd.DateOffset(months=i + 1)).strftime("%Y-%m")
    for i in range(FORECAST_MONTHS)
]

pred_sales = sales_model.predict(future_nums)
pred_profit = profit_model.predict(future_nums)
pred_margin = (pred_profit / pred_sales * 100).round(2)

resid_s = y_train_s - sales_model.predict(X_train)
ci_s = resid_s.std()
resid_p = y_train_p - profit_model.predict(X_train)
ci_p = resid_p.std()

forecast_df = pd.DataFrame({
    "Period": future_labels,
    "Predicted_Sales": pred_sales.round(2),
    "Sales_Lower_95": (pred_sales - 1.96 * ci_s).round(2),
    "Sales_Upper_95": (pred_sales + 1.96 * ci_s).round(2),
    "Predicted_Profit": pred_profit.round(2),
    "Profit_Lower_95": (pred_profit - 1.96 * ci_p).round(2),
    "Profit_Upper_95": (pred_profit + 1.96 * ci_p).round(2),
    "Predicted_Margin_%": pred_margin,
})

print(f"\n  {FORECAST_MONTHS}-Month Forecast")
print(f"  {'Period':<10} {'Pred Sales':>14} {'95% CI':>22} {'Pred Profit':>14} {'Margin':>8}")
print(f"  {'-' * 72}")
for _, row in forecast_df.iterrows():
    ci_str = f"[${row['Sales_Lower_95']/1e3:.0f}K - ${row['Sales_Upper_95']/1e3:.0f}K]"
    print(
        f"  {row['Period']:<10} ${row['Predicted_Sales']:>12,.0f} {ci_str:>22}"
        f" ${row['Predicted_Profit']:>12,.0f}  {row['Predicted_Margin_%']:>6.1f}%"
    )

print("\n  Forecast Totals")
print("  " + "-" * 48)
print(f"    Total predicted sales  : ${pred_sales.sum():>12,.2f}")
print(f"    Total predicted profit : ${pred_profit.sum():>12,.2f}")
print(f"    Avg predicted margin   : {pred_margin.mean():>11.2f}%")

forecast_df.to_csv(DATA_FORECAST, index=False)
print(f"\n  Forecast saved: {DATA_FORECAST}")

fig, axes = plt.subplots(2, 1, figsize=(16, 11), sharex=False)
fig.suptitle("Sales & Profit Forecast - Linear Regression Model", fontsize=15, fontweight="bold", y=0.98)

plt.rcParams.update({
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

for ax, col, pred_vals, ci_lo, ci_hi, color, label in [
    (axes[0], "Sales", pred_sales, pred_sales - 1.96 * ci_s, pred_sales + 1.96 * ci_s, BLUE, "Sales"),
    (axes[1], "Profit", pred_profit, pred_profit - 1.96 * ci_p, pred_profit + 1.96 * ci_p, GREEN, "Profit"),
]:
    hist_x = monthly["Period_Num"].values
    hist_y = monthly[col].values
    fit_y = sales_model.predict(monthly[["Period_Num"]]) if col == "Sales" else profit_model.predict(monthly[["Period_Num"]])
    future_x = future_nums.flatten()

    ax.plot(hist_x, hist_y, color=color, lw=1.8, alpha=0.8, label=f"Actual {label}")
    ax.plot(hist_x, fit_y, color=RED, lw=1.8, ls="--", alpha=0.7, label="Fitted trend")
    ax.plot(future_x, pred_vals, color=AMBER, lw=2.5, ls="-.", marker="D", ms=8, label=f"Forecast {label}", zorder=8)
    ax.fill_between(future_x, ci_lo, ci_hi, alpha=0.18, color=AMBER, label="95% CI")

    divider = last_period + 0.5
    ax.axvline(divider, color="grey", ls=":", lw=1.5, alpha=0.7)
    ymin, ymax = ax.get_ylim()
    ax.text(divider + 0.3, ymin + (ymax - ymin) * 0.05, "Historical | Forecast", fontsize=8, color="grey")

    all_x = list(hist_x) + list(future_x)
    all_lb = list(monthly["YearMonth"]) + future_labels
    ax.set_xticks(all_x[::3])
    ax.set_xticklabels(all_lb[::3], rotation=40, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_ylabel(f"{label} (USD)")
    ax.set_title(f"{label} Forecast", fontweight="bold", fontsize=12)
    ax.legend(fontsize=9, loc="upper left", ncol=2)

plt.tight_layout(rect=[0, 0, 1, 0.97])
chart_path = os.path.join(CHARTS_DIR, "10_sales_forecast.png")
plt.savefig(chart_path, bbox_inches="tight", dpi=150)
plt.close()
print(f"  Chart saved: {chart_path}")
print("=" * 72)
