"""
scripts/step5_visualizations.py
================================
Generates 9 professional charts using Matplotlib and Seaborn.

Charts produced:
  01_monthly_trend.png        — Sales & Profit line chart (12 months)
  02_region_performance.png   — Region bar charts (sales + profit)
  03_category_analysis.png    — Category pie + grouped bar
  04_top_products.png         — Top 15 products horizontal bar
  05_profit_heatmap.png       — Profit margin heatmap (Category × Month)
  06_sales_rep.png            — Sales rep grouped bar
  07_quarterly_sales.png      — Quarterly stacked bar
  08_discount_scatter.png     — Discount vs Profit margin scatter
  09_yearly_growth.png        — YoY growth comparison

Run:
    python scripts/step5_visualizations.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.patches as mpatches
import seaborn as sns
import pickle
from config import DATA_CLEANED, ANALYSIS_PKL, CHARTS_DIR, PALETTE, BLUE, GREEN, AMBER, RED, DARK

os.makedirs(CHARTS_DIR, exist_ok=True)
df = pd.read_csv(DATA_CLEANED, parse_dates=["Order_Date"])
with open(ANALYSIS_PKL, "rb") as f:
    ar = pickle.load(f)

# ─── Shared Helpers ───────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family":        "DejaVu Sans",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":          True,
    "grid.alpha":         0.25,
    "grid.linestyle":     "--",
    "figure.dpi":         150,
    "savefig.dpi":        150,
})

FMT_M = lambda x, _: f"${x/1_000_000:.1f}M"
FMT_K = lambda x, _: f"${x/1_000:.0f}K"

def save(name):
    path = os.path.join(CHARTS_DIR, name)
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✓  Saved: {name}")

saved = 0

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 1 — Monthly Sales & Profit Trend (Line)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(14, 5))
m = ar["monthly"].tail(12).copy()
x = range(len(m))

ax.fill_between(x, m["Sales"],  alpha=0.12, color=BLUE)
ax.fill_between(x, m["Profit"], alpha=0.12, color=GREEN)
ax.plot(x, m["Sales"],  marker="o", color=BLUE,  lw=2.5, ms=7, label="Sales",  zorder=5)
ax.plot(x, m["Profit"], marker="s", color=GREEN, lw=2.5, ms=7, label="Profit", zorder=5)

for xi, (s, p) in enumerate(zip(m["Sales"], m["Profit"])):
    ax.annotate(f"${s/1e3:.0f}K", (xi, s), textcoords="offset points",
                xytext=(0, 9), ha="center", fontsize=7.5, color=BLUE, fontweight="bold")

ax.set_xticks(x)
ax.set_xticklabels(m["YearMonth"], rotation=40, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mtick.FuncFormatter(FMT_K))
ax.set_title("Monthly Sales & Profit Trend — Last 12 Months",
             fontsize=14, fontweight="bold", pad=14)
ax.set_ylabel("Amount (USD)")
ax.legend(fontsize=11, frameon=True)
save("01_monthly_trend.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 2 — Region Performance (dual horizontal bar)
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
r = ar["region"].sort_values("Sales")
colors = [PALETTE[i % len(PALETTE)] for i in range(len(r))]

for ax, col, title in [(axes[0],"Sales","Total Sales"),(axes[1],"Profit","Total Profit")]:
    bars = ax.barh(r["Region"], r[col], color=colors, edgecolor="white", linewidth=0.8, height=0.55)
    for bar, val in zip(bars, r[col]):
        ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height()/2,
                f"${val/1e6:.2f}M", va="center", fontsize=9, fontweight="bold")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(FMT_M))
    ax.set_title(f"Region — {title}", fontweight="bold", fontsize=12)
    ax.set_xlabel("USD")

fig.suptitle("Region-wise Performance Analysis", fontsize=14, fontweight="bold", y=1.03)
save("02_region_performance.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 3 — Category Analysis (pie + grouped bar)
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
cat = ar["category"].sort_values("Sales", ascending=False)

explode = [0.04] + [0] * (len(cat) - 1)
wedges, texts, autos = axes[0].pie(
    cat["Sales"], labels=cat["Category"], autopct="%1.1f%%",
    colors=PALETTE[:len(cat)], startangle=130,
    explode=explode, wedgeprops={"edgecolor":"white","linewidth":1.5},
)
for at in autos: at.set_fontsize(9)
axes[0].set_title("Sales Share by Category", fontweight="bold", fontsize=12)

x    = np.arange(len(cat))
w    = 0.38
axes[1].bar(x - w/2, cat["Sales"],  w, label="Sales",  color=BLUE,  alpha=0.88, edgecolor="white")
axes[1].bar(x + w/2, cat["Profit"], w, label="Profit", color=GREEN, alpha=0.88, edgecolor="white")
axes[1].set_xticks(x)
axes[1].set_xticklabels(cat["Category"], rotation=25, ha="right", fontsize=9)
axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(FMT_M))
axes[1].set_title("Sales vs Profit by Category", fontweight="bold", fontsize=12)
axes[1].legend(fontsize=10)

fig.suptitle("Category-wise Analysis", fontsize=14, fontweight="bold", y=1.03)
save("03_category_analysis.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 4 — Top 15 Products (horizontal bar)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 7))
tp = ar["top_products"].sort_values("Sales").tail(15)
colors_tp = [PALETTE[i % len(PALETTE)] for i in range(len(tp))]

bars = ax.barh(tp["Product"], tp["Sales"], color=colors_tp,
               edgecolor="white", linewidth=0.6, height=0.65)
for bar, val in zip(bars, tp["Sales"]):
    ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height()/2,
            f"${val/1e3:.0f}K", va="center", fontsize=8.5, fontweight="bold")

ax.xaxis.set_major_formatter(mtick.FuncFormatter(FMT_K))
ax.set_title("Top 15 Products by Sales Revenue", fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Total Sales (USD)")
save("04_top_products.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 5 — Profit Margin Heatmap (Category × Month)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(15, 5))
month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
heat = (df.groupby(["Category","Month_Name"])["Profit_Margin_%"]
          .mean().unstack())
heat = heat.reindex(columns=[m for m in month_order if m in heat.columns])

sns.heatmap(
    heat, annot=True, fmt=".1f", cmap="RdYlGn",
    linewidths=0.6, ax=ax, cbar_kws={"label":"Profit Margin %"},
    annot_kws={"size":9},
)
ax.set_title("Profit Margin % — Category × Month Heatmap",
             fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Month"); ax.set_ylabel("Category")
ax.tick_params(axis="x", rotation=0)
save("05_profit_heatmap.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 6 — Sales Rep Performance
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 5))
sr = ar["sales_rep"].sort_values("Sales", ascending=False)
x  = np.arange(len(sr)); w = 0.38

b1 = ax.bar(x - w/2, sr["Sales"],  w, label="Sales",  color=BLUE,  alpha=0.88, edgecolor="white")
b2 = ax.bar(x + w/2, sr["Profit"], w, label="Profit", color=GREEN, alpha=0.88, edgecolor="white")

ax.set_xticks(x)
ax.set_xticklabels(sr["Sales_Rep"], rotation=28, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mtick.FuncFormatter(FMT_M))
ax.set_title("Sales Representative Performance Leaderboard",
             fontsize=14, fontweight="bold", pad=14)
ax.set_ylabel("Amount (USD)")
ax.legend(fontsize=10)
save("06_sales_rep.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 7 — Quarterly Sales Trend (grouped bar)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 5))
q  = ar["quarterly"].copy()
qcolors = [PALETTE[int(qv)-1] for qv in q["Quarter"]]

bars = ax.bar(q["YearQuarter"], q["Sales"], color=qcolors,
              edgecolor="white", linewidth=0.7, alpha=0.88)
for bar, val in zip(bars, q["Sales"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.01,
            f"${val/1e3:.0f}K", ha="center", fontsize=8, fontweight="bold")

ax.yaxis.set_major_formatter(mtick.FuncFormatter(FMT_K))
ax.set_title("Quarterly Sales Performance (2022–2024)",
             fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Quarter"); ax.set_ylabel("Sales (USD)")
ax.tick_params(axis="x", rotation=35)

handles = [mpatches.Patch(color=PALETTE[i], label=f"Q{i+1}") for i in range(4)]
ax.legend(handles=handles, title="Quarter", fontsize=9)
save("07_quarterly_sales.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 8 — Discount vs Profit Margin (scatter + trend)
# ══════════════════════════════════════════════════════════════════════════════
from sklearn.linear_model import LinearRegression

fig, ax = plt.subplots(figsize=(10, 6))
sample = df.dropna(subset=["Discount_%","Profit_Margin_%"]).sample(
    min(1200, len(df)), random_state=42
)
cat_vals   = sample["Category"].unique()
cat_colors = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(cat_vals)}

for cat_name, grp in sample.groupby("Category"):
    ax.scatter(grp["Discount_%"], grp["Profit_Margin_%"],
               c=cat_colors[cat_name], alpha=0.55, s=35,
               label=cat_name, edgecolors="none")

# Trend line
X_lr = sample[["Discount_%"]].values
y_lr = sample["Profit_Margin_%"].values
model_lr = LinearRegression().fit(X_lr, y_lr)
xr = np.linspace(0, 20, 100).reshape(-1, 1)
ax.plot(xr, model_lr.predict(xr), color=RED, lw=2.2,
        linestyle="--", label="Trend line", zorder=10)

ax.set_title("Discount % vs Profit Margin % by Category",
             fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Discount (%)"); ax.set_ylabel("Profit Margin (%)")
ax.legend(fontsize=9, ncol=2, loc="upper right")
save("08_discount_scatter.png")

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 9 — Year-over-Year Growth Comparison
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
y = ar["yearly"].copy()
years = y["Year"].astype(str).tolist()

axes[0].bar(years, y["Sales"],  color=[PALETTE[i] for i in range(len(y))],
            edgecolor="white", alpha=0.9, width=0.5)
axes[0].bar(years, y["Profit"], bottom=0, color=[GREEN]*len(y),
            edgecolor="white", alpha=0.6, width=0.5)
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(FMT_M))
axes[0].set_title("Annual Sales & Profit", fontweight="bold", fontsize=12)
axes[0].set_ylabel("USD")
legend_els = [mpatches.Patch(color=PALETTE[0], label="Sales"),
              mpatches.Patch(color=GREEN,       label="Profit (overlay)")]
axes[0].legend(handles=legend_els, fontsize=9)

growth = y[y["Sales_Growth_%"].notna()].copy()
bar_colors = [GREEN if v >= 0 else RED for v in growth["Sales_Growth_%"]]
axes[1].bar(growth["Year"].astype(str), growth["Sales_Growth_%"],
            color=bar_colors, alpha=0.85, width=0.5, edgecolor="white")
axes[1].axhline(0, color="grey", linewidth=1, linestyle="--")
axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda v,_: f"{v:.0f}%"))
axes[1].set_title("Year-over-Year Sales Growth %", fontweight="bold", fontsize=12)
axes[1].set_ylabel("Growth %")

for bar, val in zip(axes[1].patches, growth["Sales_Growth_%"]):
    axes[1].text(bar.get_x() + bar.get_width()/2,
                 bar.get_height() + (0.3 if val >= 0 else -1.2),
                 f"{val:+.1f}%", ha="center", fontsize=10, fontweight="bold")

fig.suptitle("Year-over-Year Performance", fontsize=14, fontweight="bold", y=1.03)
save("09_yearly_growth.png")

print(f"\n  ✓  All 9 charts saved to: {CHARTS_DIR}")
