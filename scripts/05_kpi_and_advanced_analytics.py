"""
Phase 3 — KPI Dashboard (calculations)
Phase 6 — Advanced Analytics: RFM, ABC, Pareto, Cohort, Basket
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from itertools import combinations
from collections import Counter

DATA = "/home/claude/project/data"
CHARTS = "/home/claude/project/charts"
OUT = "/home/claude/project/outputs"

master = pd.read_csv(f"{DATA}/master_table.csv", parse_dates=["Order_Date"])
orders = pd.read_csv(f"{DATA}/orders_clean.csv", parse_dates=["Order_Date"])
customers = pd.read_csv(f"{DATA}/customers_clean.csv")
products = pd.read_csv(f"{DATA}/products_clean.csv")

# ============================================================
# PHASE 3: KPI DASHBOARD
# ============================================================
total_revenue = master["Sales"].sum()
total_orders = master["Order_ID"].nunique()
aov = total_revenue / total_orders
total_profit = master["Profit"].sum()
profit_margin = total_profit / total_revenue * 100
avg_discount = master["Discount"].mean() * 100

cust_orders = master.groupby("Customer_ID")["Order_ID"].nunique()
repeat_pct = (cust_orders > 1).mean() * 100
clv = master.groupby("Customer_ID")["Sales"].sum().mean()

# revenue growth: latest full year vs prior full year
yearly = master.groupby("Year")["Sales"].sum()
years_sorted = sorted(yearly.index)
if len(years_sorted) >= 2:
    rev_growth = (yearly[years_sorted[-1]] - yearly[years_sorted[-2]]) / yearly[years_sorted[-2]] * 100
else:
    rev_growth = np.nan

yearly_profit = master.groupby("Year")["Profit"].sum()
if len(years_sorted) >= 2:
    profit_growth = (yearly_profit[years_sorted[-1]] - yearly_profit[years_sorted[-2]]) / yearly_profit[years_sorted[-2]] * 100
else:
    profit_growth = np.nan

kpis = pd.DataFrame([
    {"KPI": "Total Revenue", "Value": round(total_revenue, 2)},
    {"KPI": "Total Orders", "Value": total_orders},
    {"KPI": "Average Order Value", "Value": round(aov, 2)},
    {"KPI": "Total Profit", "Value": round(total_profit, 2)},
    {"KPI": "Profit Margin %", "Value": round(profit_margin, 2)},
    {"KPI": "Customer Lifetime Value (avg)", "Value": round(clv, 2)},
    {"KPI": "Repeat Customer %", "Value": round(repeat_pct, 2)},
    {"KPI": "Average Discount %", "Value": round(avg_discount, 2)},
    {"KPI": f"Revenue Growth % ({years_sorted[-2]}->{years_sorted[-1]})", "Value": round(rev_growth, 2)},
    {"KPI": f"Profit Growth % ({years_sorted[-2]}->{years_sorted[-1]})", "Value": round(profit_growth, 2)},
])
kpis.to_csv(f"{OUT}/kpi_summary.csv", index=False)
print(kpis.to_string(index=False))

# ============================================================
# PHASE 6a: RFM ANALYSIS
# ============================================================
snapshot_date = master["Order_Date"].max() + pd.Timedelta(days=1)
rfm = master.groupby("Customer_ID").agg(
    Recency=("Order_Date", lambda x: (snapshot_date - x.max()).days),
    Frequency=("Order_ID", "nunique"),
    Monetary=("Sales", "sum"),
).reset_index()

rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5,4,3,2,1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 5, labels=[1,2,3,4,5]).astype(int)
rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

def segment(row):
    if row["R_Score"] >= 4 and row["F_Score"] >= 4 and row["M_Score"] >= 4:
        return "Champions"
    elif row["F_Score"] >= 4 and row["M_Score"] >= 3:
        return "Loyal Customers"
    elif row["R_Score"] >= 4 and row["F_Score"] <= 2:
        return "New Customers"
    elif row["R_Score"] <= 2 and row["F_Score"] >= 3:
        return "At Risk"
    elif row["R_Score"] <= 2 and row["F_Score"] <= 2:
        return "Lost Customers"
    else:
        return "Potential Loyalist"

rfm["Segment"] = rfm.apply(segment, axis=1)
rfm = rfm.merge(customers[["Customer_ID","Name","City","Segment" if False else "Segment"]] if False else customers[["Customer_ID","Name","City"]], on="Customer_ID", how="left")
rfm.to_csv(f"{OUT}/rfm_analysis.csv", index=False)

seg_counts = rfm["Segment"].value_counts()
fig, ax = plt.subplots(figsize=(8,5))
seg_counts.sort_values().plot(kind="barh", ax=ax, color="#7c3aed")
ax.set_title("Customer Segments — RFM Analysis")
ax.set_xlabel("Number of Customers")
fig.tight_layout(); fig.savefig(f"{CHARTS}/10_rfm_segments.png"); plt.close(fig)

print("\nRFM Segments:\n", seg_counts)

# ============================================================
# PHASE 6b: ABC ANALYSIS
# ============================================================
prod_rev = master.groupby("Product_ID").agg(
    Product_Name=("Product_Name","first"), Sales=("Sales","sum")
).sort_values("Sales", ascending=False).reset_index()
prod_rev["Cum_Sales"] = prod_rev["Sales"].cumsum()
prod_rev["Cum_Pct"] = prod_rev["Cum_Sales"] / prod_rev["Sales"].sum() * 100

def abc_class(pct):
    if pct <= 70:
        return "A"
    elif pct <= 90:
        return "B"
    else:
        return "C"

prod_rev["ABC_Class"] = prod_rev["Cum_Pct"].apply(abc_class)
prod_rev.to_csv(f"{OUT}/abc_analysis.csv", index=False)

abc_summary = prod_rev.groupby("ABC_Class").agg(
    Products=("Product_ID","count"), Sales=("Sales","sum")
)
abc_summary["Sales_Pct"] = abc_summary["Sales"] / abc_summary["Sales"].sum() * 100
print("\nABC Analysis Summary:\n", abc_summary)

fig, ax = plt.subplots(figsize=(6,5))
ax.pie(abc_summary["Products"], labels=[f"Class {c} ({n} products)" for c,n in abc_summary["Products"].items()],
       autopct="%1.1f%%", colors=["#16a34a","#f59e0b","#dc2626"])
ax.set_title("ABC Analysis — Product Count by Class")
fig.tight_layout(); fig.savefig(f"{CHARTS}/11_abc_analysis.png"); plt.close(fig)

# ============================================================
# PHASE 6c: PARETO ANALYSIS (80/20)
# ============================================================
n_products = len(prod_rev)
pct_products_for_80 = (prod_rev["Cum_Pct"] <= 80).sum() / n_products * 100
print(f"\nPareto: {pct_products_for_80:.1f}% of products generate 80% of revenue")

fig, ax1 = plt.subplots(figsize=(10,5))
x = np.arange(1, len(prod_rev)+1)
ax1.bar(x, prod_rev["Sales"], color="#2563eb", width=1.0)
ax1.set_xlabel("Products (ranked by revenue)")
ax1.set_ylabel("Sales (₹)", color="#2563eb")
ax2 = ax1.twinx()
ax2.plot(x, prod_rev["Cum_Pct"], color="#dc2626", linewidth=2)
ax2.axhline(80, color="gray", linestyle="--", linewidth=1)
ax2.set_ylabel("Cumulative % of Revenue", color="#dc2626")
ax1.set_title(f"Pareto Analysis: {pct_products_for_80:.1f}% of products drive 80% of revenue")
fig.tight_layout(); fig.savefig(f"{CHARTS}/12_pareto_analysis.png"); plt.close(fig)

with open(f"{OUT}/pareto_summary.txt","w") as f:
    f.write(f"{pct_products_for_80:.1f}% of products ({int(round(n_products*pct_products_for_80/100))} of {n_products}) generate 80% of total revenue.\n")

# ============================================================
# PHASE 6d: COHORT ANALYSIS (monthly retention)
# ============================================================
first_purchase = master.groupby("Customer_ID")["Order_Date"].min().dt.to_period("M")
master["Cohort_Month"] = master["Customer_ID"].map(first_purchase)
master["Order_Month"] = master["Order_Date"].dt.to_period("M")
master["Cohort_Index"] = (master["Order_Month"] - master["Cohort_Month"]).apply(lambda x: x.n)

cohort_data = master.groupby(["Cohort_Month","Cohort_Index"])["Customer_ID"].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index="Cohort_Month", columns="Cohort_Index", values="Customer_ID")
cohort_size = cohort_pivot.iloc[:,0]
retention = cohort_pivot.divide(cohort_size, axis=0) * 100
retention.index = retention.index.astype(str)
retention.to_csv(f"{OUT}/cohort_retention.csv")

fig, ax = plt.subplots(figsize=(12,7))
im = ax.imshow(retention.iloc[:, :13], cmap="YlGnBu", aspect="auto", vmin=0, vmax=100)
ax.set_xticks(range(min(13, retention.shape[1])))
ax.set_yticks(range(len(retention)))
ax.set_yticklabels(retention.index, fontsize=7)
ax.set_xlabel("Months Since First Purchase")
ax.set_title("Cohort Retention Heatmap (%)")
plt.colorbar(im, ax=ax, label="Retention %")
fig.tight_layout(); fig.savefig(f"{CHARTS}/13_cohort_retention.png"); plt.close(fig)

# ============================================================
# PHASE 6e: MARKET BASKET ANALYSIS (products frequently bought together)
# Approximate "baskets" as products purchased by the same customer within the same week
# ============================================================
master["Week"] = master["Order_Date"].dt.to_period("W").astype(str)
basket_groups = master.groupby(["Customer_ID","Week"])["Product_Name"].apply(lambda x: sorted(set(x))).reset_index()
basket_groups = basket_groups[basket_groups["Product_Name"].apply(len) > 1]

pair_counter = Counter()
for prods in basket_groups["Product_Name"]:
    for pair in combinations(prods, 2):
        pair_counter[pair] += 1

top_pairs = pair_counter.most_common(20)
basket_df = pd.DataFrame([(a, b, c) for (a,b),c in top_pairs], columns=["Product_A","Product_B","Times_Bought_Together"])
basket_df.to_csv(f"{OUT}/basket_analysis.csv", index=False)
print("\nTop product pairs:\n", basket_df.head(10))

print("\nPhase 3 & 6 complete.")
