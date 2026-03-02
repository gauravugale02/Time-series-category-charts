"""
=============================================================================
  Project 1 — Time Series & Category Charts
  Data Science Week 2 | Syntecxhub Internship
=============================================================================
  This script:
    1. Generates a synthetic sales dataset (365 days × 5 categories × 4 regions)
    2. Creates 7 publication-quality charts (line, bar, pie)
    3. Saves every chart as a 300-dpi PNG in the  charts/  folder
    4. Exports a written summary  (chart_summary.txt)  discussing chart
       choices, formatting decisions, and key findings.
=============================================================================
"""

import os
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import seaborn as sns
from datetime import datetime, timedelta

# ──────────────────── configuration ────────────────────
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
DATA_FILE  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data.csv")
SUMMARY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chart_summary.txt")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ──────────── seaborn + matplotlib global style ────────
sns.set_theme(style="whitegrid", font_scale=1.1)
plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "font.family": "sans-serif",
    "axes.titleweight": "bold",
    "axes.titlesize": 14,
    "axes.labelsize": 12,
})

# colour palette – one colour per category
CATEGORY_COLORS = {
    "Electronics": "#2196F3",
    "Clothing":    "#E91E63",
    "Groceries":   "#4CAF50",
    "Books":       "#FF9800",
    "Sports":      "#9C27B0",
}
REGION_COLORS = {
    "North": "#1565C0",
    "South": "#C62828",
    "East":  "#2E7D32",
    "West":  "#F57F17",
}

# ═══════════════════════════════════════════════════════
#  STEP 1 — Generate synthetic sales dataset
# ═══════════════════════════════════════════════════════
print("[1/8] Generating synthetic sales dataset …")

CATEGORIES = list(CATEGORY_COLORS.keys())
REGIONS    = list(REGION_COLORS.keys())

# realistic price ranges per category
UNIT_PRICE = {
    "Electronics": 299.99,
    "Clothing":     49.99,
    "Groceries":    12.99,
    "Books":        19.99,
    "Sports":       79.99,
}

# units-sold base range per category (daily, per region)
UNITS_RANGE = {
    "Electronics": (5, 25),
    "Clothing":    (15, 60),
    "Groceries":   (50, 150),
    "Books":       (10, 40),
    "Sports":      (8, 35),
}

start_date = datetime(2024, 1, 1)
rows = []
for day_offset in range(366):                    # 2024 is a leap year
    date = start_date + timedelta(days=day_offset)
    for cat in CATEGORIES:
        for region in REGIONS:
            lo, hi = UNITS_RANGE[cat]
            # add a small seasonal boost in Q4 (Oct-Dec) for all categories
            seasonal = 1.25 if date.month >= 10 else 1.0
            units = int(np.random.randint(lo, hi + 1) * seasonal)
            price = UNIT_PRICE[cat]
            revenue = round(units * price, 2)
            rows.append({
                "Date": date.strftime("%Y-%m-%d"),
                "Product_Category": cat,
                "Region": region,
                "Units_Sold": units,
                "Unit_Price": price,
                "Revenue": revenue,
            })

df = pd.DataFrame(rows)
df["Date"] = pd.to_datetime(df["Date"])
df.to_csv(DATA_FILE, index=False)
print(f"   → saved {len(df)} rows to sales_data.csv")

# helper columns
df["Month"]   = df["Date"].dt.to_period("M")
df["Quarter"] = df["Date"].dt.to_period("Q")

# ═══════════════════════════════════════════════════════
#  STEP 2 — Chart 1: Daily Sales Trend (Line Chart)
# ═══════════════════════════════════════════════════════
print("[2/8] Chart 1 — Daily Sales Trend …")

daily = df.groupby("Date")["Revenue"].sum().reset_index()
daily["Rolling_7d"] = daily["Revenue"].rolling(7, center=True).mean()

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(daily["Date"], daily["Revenue"], linewidth=0.6, alpha=0.45,
        color="#90CAF9", label="Daily Revenue")
ax.plot(daily["Date"], daily["Rolling_7d"], linewidth=2.2,
        color="#1565C0", label="7-Day Rolling Average")
ax.set_title("Daily Total Revenue — 2024")
ax.set_xlabel("Date")
ax.set_ylabel("Revenue (₹)")
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
ax.legend(loc="upper left", frameon=True, framealpha=0.9)
ax.grid(axis="y", alpha=0.3)
sns.despine(left=True, bottom=True)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "01_daily_sales_trend.png"))
plt.close(fig)
print("   → saved 01_daily_sales_trend.png")

# ═══════════════════════════════════════════════════════
#  STEP 3 — Chart 2: Monthly Sales by Category (Line)
# ═══════════════════════════════════════════════════════
print("[3/8] Chart 2 — Monthly Sales by Category …")

monthly_cat = (df.groupby(["Month", "Product_Category"])["Revenue"]
                 .sum()
                 .reset_index())
monthly_cat["Month_dt"] = monthly_cat["Month"].dt.to_timestamp()

fig, ax = plt.subplots(figsize=(14, 6))
for cat in CATEGORIES:
    subset = monthly_cat[monthly_cat["Product_Category"] == cat]
    ax.plot(subset["Month_dt"], subset["Revenue"],
            marker="o", markersize=5, linewidth=2,
            color=CATEGORY_COLORS[cat], label=cat)
ax.set_title("Monthly Revenue by Product Category — 2024")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (₹)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
ax.legend(title="Category", loc="upper left", frameon=True, framealpha=0.9)
ax.grid(axis="y", alpha=0.3)
sns.despine(left=True, bottom=True)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "02_monthly_sales_by_category.png"))
plt.close(fig)
print("   → saved 02_monthly_sales_by_category.png")

# ═══════════════════════════════════════════════════════
#  STEP 4 — Chart 3: Quarterly Revenue (Line Chart)
# ═══════════════════════════════════════════════════════
print("[4/8] Chart 3 — Quarterly Revenue …")

quarterly = (df.groupby("Quarter")["Revenue"]
               .sum()
               .reset_index())
quarterly["Q_label"] = quarterly["Quarter"].astype(str)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(quarterly["Q_label"], quarterly["Revenue"],
        marker="s", markersize=10, linewidth=2.5,
        color="#1565C0", markerfacecolor="#E3F2FD", markeredgewidth=2)
for i, row in quarterly.iterrows():
    ax.annotate(f"₹{row['Revenue']:,.0f}",
                (row["Q_label"], row["Revenue"]),
                textcoords="offset points", xytext=(0, 14),
                ha="center", fontsize=10, fontweight="bold", color="#1565C0")
ax.set_title("Quarterly Total Revenue — 2024")
ax.set_xlabel("Quarter")
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
ax.grid(axis="y", alpha=0.3)
sns.despine(left=True, bottom=True)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "03_quarterly_revenue.png"))
plt.close(fig)
print("   → saved 03_quarterly_revenue.png")

# ═══════════════════════════════════════════════════════
#  STEP 5 — Chart 4: Revenue by Category (Bar Chart)
# ═══════════════════════════════════════════════════════
print("[5/8] Chart 4 — Revenue by Category (Bar) …")

cat_rev = (df.groupby("Product_Category")["Revenue"]
             .sum()
             .sort_values(ascending=False)
             .reset_index())

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(cat_rev["Product_Category"], cat_rev["Revenue"],
              color=[CATEGORY_COLORS[c] for c in cat_rev["Product_Category"]],
              edgecolor="white", linewidth=1.2, width=0.6)
for bar in bars:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, h + h * 0.01,
            f"₹{h:,.0f}", ha="center", va="bottom",
            fontweight="bold", fontsize=10)
ax.set_title("Total Revenue by Product Category — 2024")
ax.set_xlabel("Product Category")
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
ax.set_ylim(0, cat_rev["Revenue"].max() * 1.15)
ax.grid(axis="y", alpha=0.3)
sns.despine(left=True, bottom=True)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "04_revenue_by_category_bar.png"))
plt.close(fig)
print("   → saved 04_revenue_by_category_bar.png")

# ═══════════════════════════════════════════════════════
#  STEP 6 — Chart 5: Region × Category Grouped Bar
# ═══════════════════════════════════════════════════════
print("[6/8] Chart 5 — Region × Category Grouped Bar …")

region_cat = (df.groupby(["Region", "Product_Category"])["Revenue"]
                .sum()
                .reset_index())

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(REGIONS))
width = 0.15
for i, cat in enumerate(CATEGORIES):
    subset = region_cat[region_cat["Product_Category"] == cat]
    # ensure order matches REGIONS
    subset = subset.set_index("Region").reindex(REGIONS).reset_index()
    ax.bar(x + i * width, subset["Revenue"], width,
           label=cat, color=CATEGORY_COLORS[cat], edgecolor="white", linewidth=0.8)
ax.set_title("Revenue by Region & Category — 2024")
ax.set_xlabel("Region")
ax.set_ylabel("Revenue (₹)")
ax.set_xticks(x + width * 2)
ax.set_xticklabels(REGIONS)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
ax.legend(title="Category", loc="upper right", frameon=True, framealpha=0.9)
ax.grid(axis="y", alpha=0.3)
sns.despine(left=True, bottom=True)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "05_region_category_grouped_bar.png"))
plt.close(fig)
print("   → saved 05_region_category_grouped_bar.png")

# ═══════════════════════════════════════════════════════
#  STEP 7 — Chart 6: Category Share (Pie Chart)
# ═══════════════════════════════════════════════════════
print("[7/8] Chart 6 — Category Revenue Share (Pie) …")

cat_totals = df.groupby("Product_Category")["Revenue"].sum()
cat_totals = cat_totals.reindex(CATEGORIES)

fig, ax = plt.subplots(figsize=(8, 8))
wedges, texts, autotexts = ax.pie(
    cat_totals,
    labels=cat_totals.index,
    autopct="%1.1f%%",
    startangle=140,
    colors=[CATEGORY_COLORS[c] for c in cat_totals.index],
    pctdistance=0.78,
    wedgeprops=dict(edgecolor="white", linewidth=2),
    textprops=dict(fontsize=12),
)
for at in autotexts:
    at.set_fontweight("bold")
    at.set_fontsize(11)
ax.set_title("Revenue Share by Product Category — 2024", pad=20)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "06_category_share_pie.png"))
plt.close(fig)
print("   → saved 06_category_share_pie.png")

# ═══════════════════════════════════════════════════════
#  STEP 8 — Chart 7: Region Share (Pie Chart)
# ═══════════════════════════════════════════════════════
print("[8/8] Chart 7 — Region Revenue Share (Pie) …")

region_totals = df.groupby("Region")["Revenue"].sum()
region_totals = region_totals.reindex(REGIONS)

fig, ax = plt.subplots(figsize=(8, 8))
explode = [0.03] * len(REGIONS)
wedges, texts, autotexts = ax.pie(
    region_totals,
    labels=region_totals.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=[REGION_COLORS[r] for r in region_totals.index],
    pctdistance=0.78,
    explode=explode,
    wedgeprops=dict(edgecolor="white", linewidth=2),
    textprops=dict(fontsize=12),
)
for at in autotexts:
    at.set_fontweight("bold")
    at.set_fontsize(11)
    at.set_color("white")
ax.set_title("Revenue Share by Region — 2024", pad=20)
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "07_region_share_pie.png"))
plt.close(fig)
print("   → saved 07_region_share_pie.png")

# ═══════════════════════════════════════════════════════
#  STEP 9 — Export Chart Summary
# ═══════════════════════════════════════════════════════
print()
print("Writing chart_summary.txt …")

# compute stats for the summary
total_revenue = df["Revenue"].sum()
top_category = cat_totals.idxmax()
top_cat_pct = cat_totals.max() / total_revenue * 100
q4_rev = df[df["Date"].dt.quarter == 4]["Revenue"].sum()
q1_rev = df[df["Date"].dt.quarter == 1]["Revenue"].sum()
q4_growth = ((q4_rev - q1_rev) / q1_rev) * 100
top_region = region_totals.idxmax()

summary = f"""
================================================================================
  CHART SUMMARY — Time Series & Category Charts
  Project 1 | Data Science Week 2 | Syntecxhub Internship
================================================================================

DATASET OVERVIEW
----------------
• Source       : Synthetic sales data for the year 2024
• Rows         : {len(df):,} (daily records × 5 categories × 4 regions)
• Columns      : Date, Product_Category, Region, Units_Sold, Unit_Price, Revenue
• Total Revenue: ₹{total_revenue:,.2f}

CHART CHOICES & RATIONALE
--------------------------

1. Daily Sales Trend (Line Chart)
   → A line chart is the natural choice for time-series data because it
     highlights the temporal ordering and makes trends, seasonality, and
     anomalies immediately visible.  A 7-day rolling average is overlaid
     to smooth out daily noise and reveal the underlying trend.

2. Monthly Sales by Category (Multi-Line Chart)
   → Multiple lines on the same axes let us compare each category's monthly
     trajectory side by side.  Distinct colours and markers make it easy to
     track individual categories while still seeing relative performance.

3. Quarterly Revenue (Line Chart with Annotations)
   → Quarterly aggregation removes daily fluctuations and shows the broader
     seasonal pattern.  Data-point annotations give the exact figures at a
     glance without requiring the reader to estimate from the y-axis.

4. Revenue by Category (Bar Chart)
   → Bar charts are ideal for comparing discrete categories.  Sorted bars
     (highest to lowest) guide the eye intuitively.  Value labels on top
     eliminate ambiguity.

5. Region × Category Grouped Bar Chart
   → A grouped bar chart reveals how each category performs across regions.
     Grouping by region (x-axis) with colour-coded category bars lets
     readers make both within-region and across-region comparisons.

6. Category Revenue Share (Pie Chart)
   → A pie chart effectively communicates part-to-whole relationships when
     there are fewer than 7 slices.  Percentage labels make each category's
     contribution instantly clear.

7. Region Revenue Share (Pie Chart)
   → Similarly, a four-slice pie chart shows regional contribution to total
     revenue.  The slight "explode" effect adds visual emphasis to the
     largest slice.

FORMATTING & LABELLING
-----------------------
• All charts use a consistent colour palette per category / region.
• Axis labels include units (₹) and use comma-separated thousands.
• Legends are placed to avoid overlapping data; frames have slight
  transparency for readability.
• Charts are saved at 300 dpi for print-quality output.
• seaborn's "whitegrid" style provides clean gridlines without clutter.
• sns.despine() removes unnecessary borders for a modern aesthetic.

KEY FINDINGS
-------------
• "{top_category}" dominates total revenue ({top_cat_pct:.1f}% share),
  driven by high unit prices or high sales volume.
• Q4 revenue is approximately {q4_growth:.1f}% higher than Q1, consistent
  with the seasonal uplift built into Oct–Dec sales.
• All four regions contribute roughly equally (~25% each), indicating a
  well-distributed customer base.  "{top_region}" leads marginally.
• The 7-day rolling average on the daily chart clearly shows a step-up in
  revenue starting in October, confirming the seasonal effect.

OUTPUT FILES
-------------
  charts/01_daily_sales_trend.png
  charts/02_monthly_sales_by_category.png
  charts/03_quarterly_revenue.png
  charts/04_revenue_by_category_bar.png
  charts/05_region_category_grouped_bar.png
  charts/06_category_share_pie.png
  charts/07_region_share_pie.png
  chart_summary.txt  (this file)
================================================================================
"""

with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
    f.write(summary.strip())
print(f"   → saved chart_summary.txt")

print()
print("=" * 60)
print("  ✅  All 7 charts + summary exported successfully!")
print("=" * 60)
