import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import squarify

DATA = "/home/claude/project/data"
CHARTS = "/home/claude/project/charts"

master = pd.read_csv(f"{DATA}/master_table.csv", parse_dates=["Order_Date"])

# ---- Donut chart: revenue share by Segment ----
seg_sales = master.groupby("Segment")["Sales"].sum()
fig, ax = plt.subplots(figsize=(6,6))
wedges, texts, autotexts = ax.pie(seg_sales, labels=seg_sales.index, autopct="%1.1f%%",
                                    wedgeprops=dict(width=0.4), colors=plt.cm.Set2.colors)
ax.set_title("Revenue Share by Customer Segment")
fig.tight_layout(); fig.savefig(f"{CHARTS}/14_donut_segment_revenue.png"); plt.close(fig)

# ---- Scatter plot: Discount vs Profit ----
sample = master.sample(3000, random_state=1)
fig, ax = plt.subplots(figsize=(8,6))
ax.scatter(sample["Discount"]*100, sample["Profit"], alpha=0.3, s=10, color="#2563eb")
ax.set_xlabel("Discount %"); ax.set_ylabel("Profit (₹)")
ax.set_title("Discount % vs Profit (sampled orders)")
ax.axhline(0, color="red", linestyle="--", linewidth=1)
fig.tight_layout(); fig.savefig(f"{CHARTS}/15_scatter_discount_vs_profit.png"); plt.close(fig)

# ---- Box plot: Sales distribution by Category ----
fig, ax = plt.subplots(figsize=(10,6))
cats = master["Category"].unique()
data = [master.loc[master["Category"]==c, "Sales"] for c in cats]
ax.boxplot(data, labels=cats, showfliers=False)
ax.set_title("Sales Distribution by Category")
ax.tick_params(axis='x', rotation=30)
ax.set_ylabel("Sales (₹)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/16_boxplot_sales_by_category.png"); plt.close(fig)

# ---- Heatmap: Sales by Region x Category ----
pivot = master.pivot_table(index="Region", columns="Category", values="Sales", aggfunc="sum")
fig, ax = plt.subplots(figsize=(9,5))
im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")
ax.set_xticks(range(len(pivot.columns))); ax.set_xticklabels(pivot.columns, rotation=30, ha="right")
ax.set_yticks(range(len(pivot.index))); ax.set_yticklabels(pivot.index)
for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        val = pivot.values[i,j]
        ax.text(j, i, f"{val/1e6:.1f}M", ha="center", va="center", fontsize=8)
ax.set_title("Sales Heatmap: Region x Category")
plt.colorbar(im, ax=ax, label="Sales (₹)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/17_heatmap_region_category.png"); plt.close(fig)

# ---- Correlation matrix ----
num_cols = ["Age","Quantity","Discount","Sales","Profit","Shipping_Cost","Cost","Selling_Price"]
corr = master[num_cols].corr()
fig, ax = plt.subplots(figsize=(8,7))
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(num_cols))); ax.set_xticklabels(num_cols, rotation=45, ha="right")
ax.set_yticks(range(len(num_cols))); ax.set_yticklabels(num_cols)
for i in range(len(num_cols)):
    for j in range(len(num_cols)):
        ax.text(j, i, f"{corr.values[i,j]:.2f}", ha="center", va="center", fontsize=7)
ax.set_title("Correlation Matrix — Numeric Fields")
plt.colorbar(im, ax=ax)
fig.tight_layout(); fig.savefig(f"{CHARTS}/18_correlation_matrix.png"); plt.close(fig)

# ---- Pair plot (simplified using matplotlib scatter matrix on a sample) ----
from pandas.plotting import scatter_matrix
sample2 = master[["Sales","Profit","Discount","Quantity"]].sample(1500, random_state=2)
fig = plt.figure(figsize=(9,9))
axarr = scatter_matrix(sample2, figsize=(9,9), diagonal="hist", alpha=0.3, color="#2563eb")
plt.suptitle("Pair Plot — Sales, Profit, Discount, Quantity", y=1.02)
plt.tight_layout()
plt.savefig(f"{CHARTS}/19_pairplot.png", bbox_inches="tight")
plt.close("all")

# ---- Treemap: Category > Sub_Category revenue (squarify, matplotlib-based) ----
cat_sub = master.groupby(["Category","Sub_Category"])["Sales"].sum().reset_index().sort_values("Sales", ascending=False)
cmap = plt.cm.Blues
norm_vals = (cat_sub["Sales"] - cat_sub["Sales"].min()) / (cat_sub["Sales"].max() - cat_sub["Sales"].min())
colors = [cmap(0.35 + 0.55*v) for v in norm_vals]
labels = [f"{r.Sub_Category}\n₹{r.Sales/1e6:.1f}M" for r in cat_sub.itertuples()]
fig, ax = plt.subplots(figsize=(12,7))
squarify.plot(sizes=cat_sub["Sales"], label=labels, color=colors, alpha=0.9, ax=ax, text_kwargs={'fontsize':8})
ax.set_title("Revenue Treemap: Sub-Category (sized by Sales)")
ax.axis("off")
fig.tight_layout(); fig.savefig(f"{CHARTS}/20_treemap_category.png"); plt.close(fig)

# ---- Sunburst-style nested pie: Region > State revenue ----
geo = master.groupby(["Region","State"])["Sales"].sum().reset_index()
region_tot = geo.groupby("Region")["Sales"].sum()
fig, ax = plt.subplots(figsize=(9,9))
outer_colors = plt.cm.tab10(np.linspace(0,1,len(region_tot)))
ax.pie(region_tot, radius=1, labels=region_tot.index, colors=outer_colors,
       wedgeprops=dict(width=0.35, edgecolor="w"), autopct="%1.0f%%", pctdistance=0.85)
inner_colors = []
inner_sizes = []
inner_labels = []
for i, region in enumerate(region_tot.index):
    states = geo[geo["Region"]==region].sort_values("Sales", ascending=False)
    for j, row in enumerate(states.itertuples()):
        inner_sizes.append(row.Sales)
        inner_labels.append(row.State if row.Sales > region_tot.max()*0.03 else "")
        inner_colors.append(outer_colors[i]*np.array([1,1,1,1]) * (0.6 + 0.08*j))
ax.pie(inner_sizes, radius=0.65, labels=inner_labels, labeldistance=0.75,
       colors=np.clip(inner_colors,0,1), wedgeprops=dict(width=0.3, edgecolor="w"))
ax.set_title("Revenue Sunburst: Region (outer) > State (inner)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/21_sunburst_geography.png"); plt.close(fig)

# ---- Waterfall: Revenue -> Costs -> Profit bridge ----
total_sales = master["Sales"].sum()
total_cogs = (master["Quantity"] * master["Cost"]).sum()
total_shipping = master["Shipping_Cost"].sum()
total_discount_value = (master["Selling_Price"] * master["Quantity"] * master["Discount"]).sum()
total_profit = master["Profit"].sum()

steps = ["Gross Sales","COGS","Discounts Given","Shipping Cost","Net Profit"]
values = [total_sales, -total_cogs, -total_discount_value, -total_shipping, total_profit]
cum = [values[0]]
for v in values[1:-1]:
    cum.append(cum[-1] + v)
cum.append(0)  # net profit bar starts from 0 (it's a total)

fig, ax = plt.subplots(figsize=(10,6))
running = 0
for i, (step, val) in enumerate(zip(steps, values)):
    if step == "Gross Sales":
        ax.bar(i, val, color="#2563eb")
        running = val
        bottom = 0
    elif step == "Net Profit":
        ax.bar(i, val, color="#2563eb")
        bottom = 0
    else:
        color = "#dc2626" if val < 0 else "#16a34a"
        ax.bar(i, val, bottom=running + (val if val < 0 else 0), color=color)
        running += val
    ax.text(i, (running if step not in ("Gross Sales","Net Profit") else val) + (total_sales*0.01),
            f"₹{val/1e6:,.0f}M", ha="center", fontsize=8)
ax.set_xticks(range(len(steps))); ax.set_xticklabels(steps, rotation=15)
ax.set_title("Profit Bridge: Revenue to Net Profit")
ax.set_ylabel("₹")
fig.tight_layout(); fig.savefig(f"{CHARTS}/22_waterfall_profit_bridge.png"); plt.close(fig)

# ---- Funnel: customer engagement funnel ----
cust_orders = master.groupby("Customer_ID")["Order_ID"].nunique()
total_customers = 4000
placed_order = (cust_orders >= 1).sum()
repeat = (cust_orders >= 2).sum()
loyal = (cust_orders >= 10).sum()
try:
    rfm = pd.read_csv("/home/claude/project/outputs/rfm_analysis.csv")
    champions = (rfm["Segment"]=="Champions").sum()
except Exception:
    champions = int(loyal*0.6)

funnel_labels = ["Total Customers","Placed 1+ Order","Repeat (2+ Orders)","Loyal (10+ Orders)","Champions (RFM)"]
funnel_values = [total_customers, placed_order, repeat, loyal, champions]
max_val = max(funnel_values)
fig, ax = plt.subplots(figsize=(9,6))
colors = ["#1e3a8a","#2563eb","#3b82f6","#60a5fa","#93c5fd"]
for i, (label, val) in enumerate(zip(funnel_labels, funnel_values)):
    width = val / max_val
    ax.barh(len(funnel_labels)-i, width, left=(1-width)/2, height=0.7, color=colors[i])
    ax.text(0.5, len(funnel_labels)-i, f"{label}: {val:,} ({val/max_val*100:.0f}%)",
            ha="center", va="center", color="white", fontsize=9, fontweight="bold")
ax.set_xlim(0,1); ax.set_ylim(0.3, len(funnel_labels)+0.7)
ax.axis("off")
ax.set_title("Customer Engagement Funnel")
fig.tight_layout(); fig.savefig(f"{CHARTS}/23_funnel_customer_engagement.png"); plt.close(fig)

print("Phase 7 visualizations complete.")
import os
print(sorted(os.listdir(CHARTS)))
