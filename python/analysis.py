#!/usr/bin/env python3
"""
CareWell Pharmacy - Sales Analysis (pandas)
============================================
Loads the raw sales export, cleans it, and answers the business questions.

All data is fictional, created for this portfolio project.

Run:
    pip install pandas matplotlib
    python python/analysis.py (from the project root)
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "pharmacy_sales_raw.csv"
OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)
CLEAN = OUTPUT / "pharmacy_sales_clean.csv"

# ---------------------------------------------------------------- 1. load
df = pd.read_csv(RAW)
print(f"Loaded {len(df):,} rows, {df.shape[1]} columns")

# ---------------------------------------------------------------- 2. clean
# 2a. exact duplicate rows (a system re-export duplicated some sales)
before = len(df)
df = df.drop_duplicates()
print(f"Removed {before - len(df)} duplicate rows")

# 2b. standardise text: trim whitespace, consistent category capitalisation
df["product_name"] = df["product_name"].str.strip()
df["category"] = df["category"].str.strip().str.title()

# 2c. dates: the export mixed ISO (2026-03-14) and US (03/14/2026) formats
df["sale_date"] = pd.to_datetime(df["sale_date"], format="mixed", dayfirst=False)

# 2d. numeric types (empty strings become NaN)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["line_total"] = pd.to_numeric(df["line_total"], errors="coerce")
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce").fillna(0)

# 2e. missing prices: fill each product's missing price with its own median
missing_price = int(df["unit_price"].isna().sum())
df["unit_price"] = df.groupby("product_id")["unit_price"].transform(
    lambda s: s.fillna(s.median())
)
df["line_total"] = df["line_total"].fillna(
    df["unit_price"] * df["quantity"] * (1 - df["discount_pct"])
)
print(f"Filled {missing_price} missing prices using each product's median price")

# 2f. impossible quantities: 999 is a classic keying error, drop those rows
outliers = int((df["quantity"] > 20).sum())
df = df[df["quantity"].isin([-1, 1, 2, 3])].copy()
print(f"Dropped {outliers} rows with impossible quantities (e.g. 999)")

# 2g. walk-in customers have no loyalty ID: keep the rows, label the group
df["customer_id"] = df["customer_id"].fillna("WALK-IN")
df["age_group"] = df["age_group"].fillna("Unknown")

df["line_total"] = df["line_total"].round(2)
df = df.reset_index(drop=True)
assert df["sale_id"].is_unique
assert not df[["unit_price", "line_total", "sale_date"]].isna().any().any()
print(f"Clean dataset: {len(df):,} rows\n")
df.to_csv(CLEAN, index=False)

# ------------------------------------------------------- 3. business numbers
sales = df[df["quantity"] > 0]              # use sales only for pre-return revenue
returns = df[df["quantity"] < 0]

total_revenue = sales["line_total"].sum()
baskets = sales["sale_id"].nunique()
avg_basket = total_revenue / baskets
items_sold = int(sales["quantity"].sum())

print("=== Headline KPIs ===")
print(f"Sales before returns:      ${total_revenue:,.2f}")
print(f"Transactions:       {baskets:,}")
print(f"Items sold:         {items_sold:,}")
print(f"Average basket:     ${avg_basket:,.2f}")
print(f"Net sales:          ${df['line_total'].sum():,.2f}")
print(f"Returned lines:     {len(returns)} ({-returns['line_total'].sum():,.2f} USD)\n")

# monthly revenue trend
monthly = (sales.groupby(sales["sale_date"].dt.to_period("M"))["line_total"]
           .sum().round(2))
print("=== Monthly revenue ===")
print(monthly.to_string())

# revenue by category
cat = (sales.groupby("category")["line_total"].sum()
       .sort_values(ascending=False).round(2))
print("\n=== Revenue by category ===")
print(cat.to_string())

# top 10 products by revenue
top = (sales.groupby("product_name")["line_total"].sum()
       .sort_values(ascending=False).head(10).round(2))
print("\n=== Top 10 products by revenue ===")
print(top.to_string())

# payment mix
pay = (sales.groupby("payment_method")["line_total"].sum()
       / total_revenue * 100).round(1)
print("\n=== Payment mix (% of revenue) ===")
print(pay.to_string())

# busiest weekday
wd = (sales.groupby(sales["sale_date"].dt.day_name())["sale_id"]
      .nunique().sort_values(ascending=False))
print("\n=== Transactions by weekday ===")
print(wd.to_string())

# loyalty: repeat customers
member_sales = sales[sales["customer_id"] != "WALK-IN"]
per_customer = member_sales.groupby("customer_id")["sale_id"].nunique()
repeat_share = (per_customer >= 2).mean() * 100
print(f"\n=== Loyalty ===")
print(f"Members who bought: {len(per_customer)}")
print(f"Members with 2+ purchases: {repeat_share:.1f}%")
print(f"Member revenue share: {member_sales['line_total'].sum() / total_revenue * 100:.1f}%")

# seasonal spotlight: Cold & Flu share of revenue by month
cf = sales[sales["category"] == "Cold & Flu"]
cf_monthly = (cf.groupby(cf["sale_date"].dt.to_period("M"))["line_total"].sum())
cf_share = (cf_monthly / monthly * 100).round(1)
print("\n=== Cold & Flu share of monthly revenue (%) ===")
print(cf_share.to_string())

# ---------------------------------------------------------------- 4. charts
plt.style.use("seaborn-v0_8-whitegrid")

monthly.plot(kind="line", marker="o", figsize=(10, 4), title="Monthly revenue (USD)")
plt.ylabel("Revenue (USD)"); plt.xlabel("Month")
plt.tight_layout(); plt.savefig(OUTPUT / "chart_monthly_revenue.png", dpi=120); plt.close()

cat.sort_values().plot(kind="barh", figsize=(10, 5), title="Revenue by category (USD)")
plt.xlabel("Revenue (USD)")
plt.tight_layout(); plt.savefig(OUTPUT / "chart_category_revenue.png", dpi=120); plt.close()

pay.sort_values().plot(kind="barh", figsize=(8, 4), title="Payment mix (share of revenue)")
plt.xlabel("Share of pre-return sales (%)")
plt.tight_layout(); plt.savefig(OUTPUT / "chart_payment_mix.png", dpi=120); plt.close()

top.sort_values().plot(kind="barh", figsize=(10, 5), title="Top 10 products by revenue (USD)")
plt.xlabel("Revenue (USD)")
plt.tight_layout(); plt.savefig(OUTPUT / "chart_top_products.png", dpi=120); plt.close()

print("\nSaved 4 charts + pharmacy_sales_clean.csv")
