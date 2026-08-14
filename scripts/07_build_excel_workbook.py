import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, LineChart, Reference

DATA = "/home/claude/project/data"
OUT = "/home/claude/project/outputs"

orders = pd.read_csv(f"{DATA}/orders_clean.csv", parse_dates=["Order_Date"])
customers = pd.read_csv(f"{DATA}/customers_clean.csv")
products = pd.read_csv(f"{DATA}/products_clean.csv")
kpis = pd.read_csv(f"{OUT}/kpi_summary.csv")
rfm = pd.read_csv(f"{OUT}/rfm_analysis.csv")
abc = pd.read_csv(f"{OUT}/abc_analysis.csv")

FONT = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="1E3A8A")
HEADER_FONT = Font(name=FONT, color="FFFFFF", bold=True, size=10)
TITLE_FONT = Font(name=FONT, bold=True, size=16, color="1E3A8A")
SUB_FONT = Font(name=FONT, size=10, italic=True, color="6B7280")
KPI_LABEL_FONT = Font(name=FONT, size=10, color="374151")
KPI_VALUE_FONT = Font(name=FONT, size=18, bold=True, color="1E3A8A")
THIN = Side(style="thin", color="D1D5DB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()

# ============================================================
# SHEET: README
# ============================================================
ws = wb.active
ws.title = "ReadMe"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 100
ws["A1"] = "Retail Business Intelligence Platform — Workbook Guide"
ws["A1"].font = TITLE_FONT
lines = [
    "",
    "This workbook is the analytics/reporting layer of the retail BI project. It complements:",
    "  • retail.db (SQLite) — full relational database for the 35 SQL queries in Phase 4",
    "  • /charts — 23 Python visualizations (EDA, RFM, ABC, Pareto, Cohort, correlation, treemap, etc.)",
    "  • Power_BI_Setup_Guide — instructions + DAX measures to rebuild the Power BI dashboard from this data",
    "",
    "SHEETS IN THIS WORKBOOK",
    "  KPI_Dashboard   — Executive KPIs, computed live with formulas from the Orders table",
    "  Orders          — Cleaned fact table (72,000 rows): one row per line-item order",
    "  Customers       — Cleaned customer dimension (4,000 rows)",
    "  Products        — Cleaned product dimension (297 SKUs)",
    "  RFM_Analysis    — Recency/Frequency/Monetary score & segment per customer (Phase 6)",
    "  ABC_Analysis    — Product revenue contribution & A/B/C classification (Phase 6)",
    "",
    "DATA MODEL (star schema, for Power BI or Excel PivotTables)",
    "  Orders[Customer_ID]  -> Customers[Customer_ID]   (many-to-one)",
    "  Orders[Product_ID]   -> Products[Product_ID]     (many-to-one)",
    "",
    "All formulas recalculate automatically — change any value in Orders and the KPI_Dashboard updates.",
]
for i, line in enumerate(lines, start=2):
    c = ws.cell(row=i, column=1, value=line)
    c.font = SUB_FONT if line and not line.isupper() else Font(name=FONT, bold=True, size=11)

# ============================================================
# SHEET: Orders (fact table)
# ============================================================
ws_o = wb.create_sheet("Orders")
orders_out = orders.copy()
orders_out["Order_Date"] = orders_out["Order_Date"].dt.strftime("%Y-%m-%d")
cols = list(orders_out.columns)
for j, col in enumerate(cols, start=1):
    cell = ws_o.cell(row=1, column=j, value=col)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center")
for i, row in enumerate(orders_out.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        ws_o.cell(row=i, column=j, value=val)
last_row = len(orders_out) + 1
last_col_letter = get_column_letter(len(cols))
tab = Table(displayName="OrdersTbl", ref=f"A1:{last_col_letter}{last_row}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws_o.add_table(tab)
for j, col in enumerate(cols, start=1):
    width = max(12, min(18, len(col)+4))
    ws_o.column_dimensions[get_column_letter(j)].width = width
ws_o.freeze_panes = "A2"

# ============================================================
# SHEET: Customers (dimension)
# ============================================================
ws_c = wb.create_sheet("Customers")
for j, col in enumerate(customers.columns, start=1):
    cell = ws_c.cell(row=1, column=j, value=col)
    cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for i, row in enumerate(customers.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        ws_c.cell(row=i, column=j, value=val)
last_row_c = len(customers)+1
last_col_c = get_column_letter(len(customers.columns))
tab_c = Table(displayName="CustomersTbl", ref=f"A1:{last_col_c}{last_row_c}")
tab_c.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws_c.add_table(tab_c)
for j, col in enumerate(customers.columns, start=1):
    ws_c.column_dimensions[get_column_letter(j)].width = max(10, len(col)+4)
ws_c.freeze_panes = "A2"

# ============================================================
# SHEET: Products (dimension)
# ============================================================
ws_p = wb.create_sheet("Products")
for j, col in enumerate(products.columns, start=1):
    cell = ws_p.cell(row=1, column=j, value=col)
    cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for i, row in enumerate(products.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        ws_p.cell(row=i, column=j, value=val)
last_row_p = len(products)+1
last_col_p = get_column_letter(len(products.columns))
tab_p = Table(displayName="ProductsTbl", ref=f"A1:{last_col_p}{last_row_p}")
tab_p.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws_p.add_table(tab_p)
for j, col in enumerate(products.columns, start=1):
    ws_p.column_dimensions[get_column_letter(j)].width = max(12, len(col)+4)
ws_p.freeze_panes = "A2"

# ============================================================
# SHEET: KPI_Dashboard (formulas referencing OrdersTbl)
# ============================================================
ws_k = wb.create_sheet("KPI_Dashboard", 1)  # position after ReadMe
ws_k.sheet_view.showGridLines = False
ws_k["A1"] = "Executive KPI Dashboard"
ws_k["A1"].font = TITLE_FONT
ws_k["A2"] = "All figures calculated live via formulas from the Orders sheet"
ws_k["A2"].font = SUB_FONT

sales_rng = f"OrdersTbl[Sales]"
profit_rng = f"OrdersTbl[Profit]"
disc_rng = f"OrdersTbl[Discount]"
orderid_rng = f"OrdersTbl[Order_ID]"

kpi_defs = [
    ("Total Revenue", f"=SUM({sales_rng})", '"₹"#,##0'),
    ("Total Orders", f"=COUNTA({orderid_rng})", "#,##0"),
    ("Average Order Value", f"=AVERAGE({sales_rng})", '"₹"#,##0'),
    ("Total Profit", f"=SUM({profit_rng})", '"₹"#,##0'),
    ("Profit Margin %", f"=SUM({profit_rng})/SUM({sales_rng})", "0.0%"),
    ("Average Discount %", f"=AVERAGE({disc_rng})", "0.0%"),
]

start_row = 4
col_positions = [("B", "C"), ("E", "F"), ("H", "I")]
for idx, (label, formula, numfmt) in enumerate(kpi_defs):
    r = start_row + (idx // 3) * 4
    box_col, _ = col_positions[idx % 3]
    box_col_idx = ws_k[f"{box_col}1"].column
    lbl_cell = ws_k.cell(row=r, column=box_col_idx, value=label)
    lbl_cell.font = KPI_LABEL_FONT
    val_cell = ws_k.cell(row=r+1, column=box_col_idx, value=formula)
    val_cell.font = KPI_VALUE_FONT
    val_cell.number_format = numfmt
    for rr in (r, r+1):
        for cc in range(box_col_idx, box_col_idx+2):
            ws_k.cell(row=rr, column=cc).border = BORDER
    ws_k.cell(row=r, column=box_col_idx).fill = PatternFill("solid", fgColor="EFF6FF")
    ws_k.cell(row=r+1, column=box_col_idx).fill = PatternFill("solid", fgColor="EFF6FF")

for col in ["B","C","D","E","F","G","H","I","J"]:
    ws_k.column_dimensions[col].width = 14

# Top 10 products by profit (formula-driven with SUMIFS against Orders/Products, computed via helper columns)
ws_k["B16"] = "Top 10 Products by Profit"
ws_k["B16"].font = Font(name=FONT, bold=True, size=12, color="1E3A8A")

# Build helper: product-level aggregation sheet using SUMIF/formulas
ws_h = wb.create_sheet("_ProductAgg")
ws_h.sheet_state = "hidden"
ws_h["A1"] = "Product_ID"; ws_h["B1"] = "Product_Name"; ws_h["C1"] = "Total_Sales"; ws_h["D1"] = "Total_Profit"
prod_ids = products["Product_ID"].tolist()
prod_names = products["Product_Name"].tolist()
for i, (pid, pname) in enumerate(zip(prod_ids, prod_names), start=2):
    ws_h.cell(row=i, column=1, value=pid)
    ws_h.cell(row=i, column=2, value=pname)
    ws_h.cell(row=i, column=3, value=f'=SUMIF(OrdersTbl[Product_ID],A{i},OrdersTbl[Sales])')
    ws_h.cell(row=i, column=4, value=f'=SUMIF(OrdersTbl[Product_ID],A{i},OrdersTbl[Profit])')
last_h = len(prod_ids)+1
tab_h = Table(displayName="ProductAggTbl", ref=f"A1:D{last_h}")
tab_h.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2")
ws_h.add_table(tab_h)

headers = ["Rank","Product Name","Total Sales","Total Profit"]
for j, h in enumerate(headers, start=2):
    cell = ws_k.cell(row=17, column=j, value=h)
    cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for rank in range(1, 11):
    r = 17 + rank
    ws_k.cell(row=r, column=2, value=rank)
    # INDEX/MATCH against the LARGE profit value (Excel-2007-safe, avoids array spill functions)
    large_formula = f"=LARGE(_ProductAgg!$D$2:$D${last_h},{rank})"
    helper_col = 12  # column L holds the Nth largest profit value (helper)
    ws_k.cell(row=r, column=helper_col, value=large_formula)
    name_formula = f'=INDEX(_ProductAgg!$B$2:$B${last_h},MATCH(L{r},_ProductAgg!$D$2:$D${last_h},0))'
    sales_formula = f'=INDEX(_ProductAgg!$C$2:$C${last_h},MATCH(L{r},_ProductAgg!$D$2:$D${last_h},0))'
    ws_k.cell(row=r, column=3, value=name_formula)
    ws_k.cell(row=r, column=4, value=sales_formula).number_format = '"₹"#,##0'
    ws_k.cell(row=r, column=5, value=f"=L{r}").number_format = '"₹"#,##0'
ws_k.column_dimensions["L"].width = 2
ws_k.column_dimensions["C"].width = 26

# ============================================================
# SHEET: RFM_Analysis
# ============================================================
ws_r = wb.create_sheet("RFM_Analysis")
rfm_out = rfm[["Customer_ID","Name","City","Recency","Frequency","Monetary","R_Score","F_Score","M_Score","RFM_Score","Segment"]]
for j, col in enumerate(rfm_out.columns, start=1):
    cell = ws_r.cell(row=1, column=j, value=col)
    cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for i, row in enumerate(rfm_out.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        ws_r.cell(row=i, column=j, value=val)
last_row_r = len(rfm_out)+1
last_col_r = get_column_letter(len(rfm_out.columns))
tab_r = Table(displayName="RFMTbl", ref=f"A1:{last_col_r}{last_row_r}")
tab_r.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws_r.add_table(tab_r)
for j, col in enumerate(rfm_out.columns, start=1):
    ws_r.column_dimensions[get_column_letter(j)].width = max(10, len(col)+4)
ws_r.freeze_panes = "A2"
ws_r["A1"].alignment = Alignment(horizontal="center")

# note about source
ws_r["N1"] = "Computed in Phase 6 (Python) — see /home/claude/project/scripts/05_kpi_and_advanced_analytics.py"
ws_r["N1"].font = SUB_FONT

# ============================================================
# SHEET: ABC_Analysis
# ============================================================
ws_a = wb.create_sheet("ABC_Analysis")
abc_out = abc[["Product_ID","Product_Name","Sales","Cum_Sales","Cum_Pct","ABC_Class"]]
for j, col in enumerate(abc_out.columns, start=1):
    cell = ws_a.cell(row=1, column=j, value=col)
    cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for i, row in enumerate(abc_out.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        ws_a.cell(row=i, column=j, value=val)
last_row_a = len(abc_out)+1
last_col_a = get_column_letter(len(abc_out.columns))
tab_a = Table(displayName="ABCTbl", ref=f"A1:{last_col_a}{last_row_a}")
tab_a.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws_a.add_table(tab_a)
for j, col in enumerate(abc_out.columns, start=1):
    ws_a.column_dimensions[get_column_letter(j)].width = max(12, len(col)+4)
ws_a.freeze_panes = "A2"

wb.save(f"{OUT}/Retail_BI_Workbook.xlsx")
print("Workbook saved.")
