"""
Phase 1 — Data Cleaning
Phase 2 — Exploratory Data Analysis (EDA)
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

plt.rcParams["figure.dpi"] = 110
plt.rcParams["font.size"] = 10
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

DATA = "/home/claude/project/data"
CHARTS = "/home/claude/project/charts"
OUT = "/home/claude/project/outputs"
log = []

def note(msg):
    print(msg)
    log.append(msg)

# ============================================================
# LOAD RAW
# ============================================================
customers = pd.read_csv(f"{DATA}/customers_raw.csv")
products = pd.read_csv(f"{DATA}/products_raw.csv")
orders = pd.read_csv(f"{DATA}/orders_raw.csv")

note(f"RAW shapes -> customers:{customers.shape} products:{products.shape} orders:{orders.shape}")

# ============================================================
# PHASE 1: DATA CLEANING
# ============================================================

# ---- Customers ----
n0 = len(customers)
customers["City"] = customers["City"].str.strip().str.title()
customers["Name"] = customers["Name"].str.strip()
before_dupe = len(customers)
customers = customers.drop_duplicates(subset="Customer_ID", keep="first")
note(f"Customers: removed {before_dupe - len(customers)} duplicate Customer_IDs")

# invalid ages -> null, then impute with segment median
bad_age = (customers["Age"] < 0) | (customers["Age"] > 100)
note(f"Customers: {bad_age.sum()} invalid ages set to NaN")
customers.loc[bad_age, "Age"] = np.nan
missing_age_before = customers["Age"].isna().sum()
customers["Age"] = customers.groupby("Segment")["Age"].transform(lambda s: s.fillna(s.median()))
customers["Age"] = customers["Age"].round().astype(int)
note(f"Customers: imputed {missing_age_before} missing ages using segment median")

customers.to_csv(f"{DATA}/customers_clean.csv", index=False)

# ---- Products ----
products["Product_Name"] = products["Product_Name"].str.strip()
zero_cost = (products["Cost"] <= 0).sum()
median_cost_by_cat = products[products["Cost"] > 0].groupby("Sub_Category")["Cost"].median()
def fix_cost(row):
    if row["Cost"] <= 0:
        return median_cost_by_cat.get(row["Sub_Category"], products["Cost"].median())
    return row["Cost"]
products["Cost"] = products.apply(fix_cost, axis=1)
note(f"Products: fixed {zero_cost} rows with zero/negative Cost using Sub_Category median")

# sanity check: selling price should exceed cost; flag violations rather than silently drop
price_below_cost = (products["Selling_Price"] < products["Cost"]).sum()
note(f"Products: {price_below_cost} rows flagged where Selling_Price < Cost (kept, flagged for review)")
products["Price_Below_Cost_Flag"] = products["Selling_Price"] < products["Cost"]

products.to_csv(f"{DATA}/products_clean.csv", index=False)

# ---- Orders ----
n0 = len(orders)
before_dupe = len(orders)
orders = orders.drop_duplicates(subset="Order_ID", keep="first")
note(f"Orders: removed {before_dupe - len(orders)} duplicate Order_IDs")

# normalize dates (mixed formats: ISO and dd/mm/yyyy)
def parse_date(x):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return pd.to_datetime(x, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT
orders["Order_Date"] = orders["Order_Date"].apply(parse_date)
bad_dates = orders["Order_Date"].isna().sum()
note(f"Orders: {bad_dates} unparseable dates (dropped)")
orders = orders.dropna(subset=["Order_Date"])

# missing shipping cost -> impute with median
miss_ship = orders["Shipping_Cost"].isna().sum()
orders["Shipping_Cost"] = orders["Shipping_Cost"].fillna(orders["Shipping_Cost"].median())
note(f"Orders: imputed {miss_ship} missing Shipping_Cost values with median")

# outlier detection on Sales using IQR, cap rather than drop (retain order, correct value flagged)
q1, q3 = orders["Sales"].quantile([0.25, 0.75])
iqr = q3 - q1
upper = q3 + 3 * iqr
outliers = orders["Sales"] > upper
note(f"Orders: {outliers.sum()} extreme Sales outliers detected (> Q3 + 3*IQR = {upper:,.0f}); capped at threshold")
orders.loc[outliers, "Sales"] = upper

# validate foreign keys
valid_cust = set(customers["Customer_ID"])
valid_prod = set(products["Product_ID"])
bad_fk = (~orders["Customer_ID"].isin(valid_cust)) | (~orders["Product_ID"].isin(valid_prod))
note(f"Orders: {bad_fk.sum()} rows with invalid Customer_ID/Product_ID references (dropped)")
orders = orders[~bad_fk]

# negative profit check (legitimate business signal, NOT an error - keep but flag)
neg_profit = (orders["Profit"] < 0).sum()
note(f"Orders: {neg_profit} rows have negative Profit (loss-making sales) — retained, this is a business signal not a data error")

note(f"CLEAN shapes -> customers:{customers.shape} products:{products.shape} orders:{orders.shape}")

orders.to_csv(f"{DATA}/orders_clean.csv", index=False)

with open(f"{OUT}/phase1_cleaning_log.txt", "w") as f:
    f.write("PHASE 1 — DATA CLEANING LOG\n" + "="*40 + "\n")
    f.write("\n".join(log))

# ============================================================
# BUILD MASTER (denormalized) TABLE for EDA
# ============================================================
master = (orders
          .merge(customers, on="Customer_ID", how="left")
          .merge(products, on="Product_ID", how="left", suffixes=("", "_prod")))
master["Order_Date"] = pd.to_datetime(master["Order_Date"])
master["Year"] = master["Order_Date"].dt.year
master["Month"] = master["Order_Date"].dt.month
master["Quarter"] = master["Order_Date"].dt.quarter
master["YearMonth"] = master["Order_Date"].dt.to_period("M").astype(str)
master["Weekday"] = master["Order_Date"].dt.day_name()
master.to_csv(f"{DATA}/master_table.csv", index=False)
note(f"Master denormalized table: {master.shape}")

# ============================================================
# PHASE 2: EDA
# ============================================================

# ---- 2.1 Sales Trend ----
monthly = master.groupby("YearMonth").agg(Sales=("Sales","sum"), Profit=("Profit","sum")).reset_index()
fig, ax1 = plt.subplots(figsize=(11,5))
ax1.plot(monthly["YearMonth"], monthly["Sales"], color="#2563eb", marker="o", ms=3, label="Sales")
ax1.set_ylabel("Sales (₹)", color="#2563eb")
ax1.tick_params(axis='x', rotation=90, labelsize=7)
ax2 = ax1.twinx()
ax2.plot(monthly["YearMonth"], monthly["Profit"], color="#16a34a", marker="s", ms=3, label="Profit")
ax2.set_ylabel("Profit (₹)", color="#16a34a")
ax1.set_title("Monthly Sales & Profit Trend (2022–2024)")
fig.tight_layout()
fig.savefig(f"{CHARTS}/01_monthly_sales_profit_trend.png")
plt.close(fig)

quarterly = master.groupby(["Year","Quarter"]).agg(Sales=("Sales","sum")).reset_index()
quarterly["Label"] = "Q" + quarterly["Quarter"].astype(str) + " " + quarterly["Year"].astype(str)
fig, ax = plt.subplots(figsize=(9,4.5))
ax.bar(quarterly["Label"], quarterly["Sales"], color="#2563eb")
ax.set_title("Quarterly Sales")
ax.tick_params(axis='x', rotation=45)
fig.tight_layout(); fig.savefig(f"{CHARTS}/02_quarterly_sales.png"); plt.close(fig)

# ---- 2.2 Profit Analysis: top/bottom products ----
prod_profit = master.groupby("Product_Name").agg(Profit=("Profit","sum"), Sales=("Sales","sum")).reset_index()
top_profit = prod_profit.sort_values("Profit", ascending=False).head(10)
bottom_profit = prod_profit.sort_values("Profit", ascending=True).head(10)

fig, axes = plt.subplots(1, 2, figsize=(13,5))
axes[0].barh(top_profit["Product_Name"][::-1], top_profit["Profit"][::-1], color="#16a34a")
axes[0].set_title("Top 10 Products by Profit")
axes[1].barh(bottom_profit["Product_Name"][::-1], bottom_profit["Profit"][::-1], color="#dc2626")
axes[1].set_title("Bottom 10 Products by Profit (Loss-Makers)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/03_top_bottom_products_profit.png"); plt.close(fig)

loss_making = prod_profit[prod_profit["Profit"] < 0].sort_values("Profit")
loss_making.to_csv(f"{OUT}/loss_making_products.csv", index=False)

# ---- 2.3 Customer Analysis ----
cust_orders = master.groupby("Customer_ID").agg(Orders=("Order_ID","nunique"), Sales=("Sales","sum")).reset_index()
repeat = (cust_orders["Orders"] > 1).sum()
onetime = (cust_orders["Orders"] == 1).sum()
note(f"Customers: {repeat} repeat buyers, {onetime} one-time buyers ({repeat/(repeat+onetime)*100:.1f}% repeat rate)")

top_customers = cust_orders.sort_values("Sales", ascending=False).head(10).merge(customers[["Customer_ID","Name","City"]], on="Customer_ID")
fig, ax = plt.subplots(figsize=(9,5))
ax.barh(top_customers["Name"][::-1], top_customers["Sales"][::-1], color="#7c3aed")
ax.set_title("Top 10 Customers by Total Sales")
fig.tight_layout(); fig.savefig(f"{CHARTS}/04_top_customers.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(5,5))
ax.pie([repeat, onetime], labels=[f"Repeat ({repeat})", f"One-time ({onetime})"],
       autopct="%1.1f%%", colors=["#2563eb","#f59e0b"])
ax.set_title("Repeat vs One-Time Customers")
fig.tight_layout(); fig.savefig(f"{CHARTS}/05_repeat_vs_onetime.png"); plt.close(fig)

# ---- 2.4 Regional Analysis ----
city_rev = master.groupby("City").agg(Sales=("Sales","sum"), Profit=("Profit","sum")).sort_values("Sales", ascending=False)
state_rev = master.groupby("State").agg(Sales=("Sales","sum"), Profit=("Profit","sum")).sort_values("Sales", ascending=False)
region_rev = master.groupby("Region").agg(Sales=("Sales","sum"), Profit=("Profit","sum")).sort_values("Sales", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(13,5))
top_city = city_rev.head(10)
axes[0].barh(top_city.index[::-1], top_city["Sales"][::-1], color="#0891b2")
axes[0].set_title("Top 10 Cities by Revenue")
bottom_city = city_rev.tail(10)
axes[1].barh(bottom_city.index[::-1], bottom_city["Sales"][::-1], color="#dc2626")
axes[1].set_title("Bottom 10 Cities by Revenue")
fig.tight_layout(); fig.savefig(f"{CHARTS}/06_city_revenue_best_worst.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7,5))
ax.bar(region_rev.index, region_rev["Sales"], color="#2563eb")
ax.set_title("Revenue by Region")
fig.tight_layout(); fig.savefig(f"{CHARTS}/07_region_revenue.png"); plt.close(fig)

city_rev.to_csv(f"{OUT}/city_revenue.csv")
state_rev.to_csv(f"{OUT}/state_revenue.csv")

# ---- 2.5 Product Analysis ----
cat_sales = master.groupby("Category").agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Qty=("Quantity","sum")).sort_values("Sales", ascending=False)
fig, ax = plt.subplots(figsize=(8,5))
ax.bar(cat_sales.index, cat_sales["Sales"], color="#f59e0b")
ax.set_title("Sales by Category")
ax.tick_params(axis='x', rotation=30)
fig.tight_layout(); fig.savefig(f"{CHARTS}/08_category_sales.png"); plt.close(fig)

top_selling = master.groupby("Product_Name").agg(Qty=("Quantity","sum")).sort_values("Qty", ascending=False).head(10)
slow_moving = master.groupby("Product_Name").agg(Qty=("Quantity","sum")).sort_values("Qty", ascending=True).head(10)
fig, axes = plt.subplots(1, 2, figsize=(13,5))
axes[0].barh(top_selling.index[::-1], top_selling["Qty"][::-1], color="#16a34a")
axes[0].set_title("Top 10 Best-Selling Products (Qty)")
axes[1].barh(slow_moving.index[::-1], slow_moving["Qty"][::-1], color="#dc2626")
axes[1].set_title("10 Slowest-Moving Products (Qty)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/09_top_slow_products.png"); plt.close(fig)

cat_sales.to_csv(f"{OUT}/category_sales.csv")

print("\nPhase 1 & 2 complete.")
print("\n".join(log[-5:]))
