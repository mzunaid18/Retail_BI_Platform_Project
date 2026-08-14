# Power BI Dashboard — Setup Guide

This project's data is fully prepared for Power BI in `Retail_BI_Workbook.xlsx` and the raw
CSVs in `/data`. Power Query / Power BI Desktop is a licensed Microsoft desktop application,
so it can't be run in this environment — this guide gives you the exact data model, DAX
measures, and page-by-page layout so you can build the five dashboards described in Phase 5
in a few minutes once you open Power BI Desktop.

## 1. Load the data

In Power BI Desktop → **Get Data → Excel** → select `Retail_BI_Workbook.xlsx` → load these
tables (they're already formatted as Excel Tables so Power BI picks up clean headers):

- `Orders` (fact table, 72,000 rows)
- `Customers` (dimension, 4,000 rows)
- `Products` (dimension, 297 rows)
- `RFM_Analysis` (Phase 6 output — one row per customer)
- `ABC_Analysis` (Phase 6 output — one row per product)

Alternatively, load `customers_clean.csv`, `products_clean.csv`, `orders_clean.csv` directly,
or point **Get Data → SQL Server/ODBC** style tools at `retail.db` (SQLite) if you have a
SQLite ODBC driver installed — the same three tables live there too.

## 2. Build the data model (star schema)

In **Model view**, create these relationships (drag `Customer_ID`/`Product_ID` between
tables — Power BI usually autodetects them):

```
Customers[Customer_ID]  1 ───< * Orders[Customer_ID]
Products[Product_ID]    1 ───< * Orders[Product_ID]
RFM_Analysis[Customer_ID] 1 ─── 1 Customers[Customer_ID]   (optional, or merge into Customers)
ABC_Analysis[Product_ID]  1 ─── 1 Products[Product_ID]     (optional, or merge into Products)
```

Also add a **Date table** for time intelligence:
`Modeling → New Table`:
```
DateTable = CALENDAR(MIN(Orders[Order_Date]), MAX(Orders[Order_Date]))
```
then mark it as a Date Table (`Table tools → Mark as Date Table`) and relate
`DateTable[Date] 1 ─── * Orders[Order_Date]`.

## 3. Core DAX measures

Paste these into a new measures table (`Modeling → New Measure`):

```DAX
Total Revenue = SUM(Orders[Sales])

Total Orders = DISTINCTCOUNT(Orders[Order_ID])

Average Order Value = DIVIDE([Total Revenue], [Total Orders])

Total Profit = SUM(Orders[Profit])

Profit Margin % = DIVIDE([Total Profit], [Total Revenue])

Total Customers = DISTINCTCOUNT(Orders[Customer_ID])

Repeat Customers = 
CALCULATE(
    DISTINCTCOUNT(Orders[Customer_ID]),
    FILTER(
        VALUES(Orders[Customer_ID]),
        CALCULATE(DISTINCTCOUNT(Orders[Order_ID])) > 1
    )
)

Repeat Customer % = DIVIDE([Repeat Customers], [Total Customers])

Average Discount % = AVERAGE(Orders[Discount])

Customer Lifetime Value = DIVIDE([Total Revenue], [Total Customers])

Revenue Growth % = 
VAR CurrentYear = [Total Revenue]
VAR PriorYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))
RETURN DIVIDE(CurrentYear - PriorYear, PriorYear)

Profit Growth % = 
VAR CurrentYear = [Total Profit]
VAR PriorYear = CALCULATE([Total Profit], SAMEPERIODLASTYEAR(DateTable[Date]))
RETURN DIVIDE(CurrentYear - PriorYear, PriorYear)

YoY Sales = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))

Shipping % of Sales = DIVIDE(SUM(Orders[Shipping_Cost]), [Total Revenue])
```

## 4. Dashboard pages (Phase 5 spec)

### Page 1 — Executive Dashboard
- 4 Card visuals: `[Total Revenue]`, `[Total Profit]`, `[Total Orders]`, `[Revenue Growth %]`
- Line chart: `Orders[Order_Date]` (by month) on X, `[Total Revenue]` + `[Total Profit]` on Y
- Slicers: Year, Region

### Page 2 — Customer Dashboard
- Donut chart: `Customers[Segment]` by `[Total Revenue]`
- Bar chart: Top 10 `Customers[Name]` by `[Total Revenue]`
- Stacked bar: `Customers[Gender]` by `[Total Revenue]`
- Histogram/bar: `Customers[Age]` binned into groups by `[Total Revenue]`
- Filled map or bar: `Customers[City]` by `[Total Customers]`
- Table: `RFM_Analysis[Segment]` by count of customers (use the pre-computed Phase 6 table)

### Page 3 — Product Dashboard
- Bar chart: Top/Bottom 10 `Products[Product_Name]` by `[Total Revenue]` and `[Total Profit]`
- Treemap: `Products[Category]` → `Products[Sub_Category]` sized by `[Total Revenue]`
- Table: `ABC_Analysis` — Product, Sales, Cumulative %, Class (conditional formatting on Class)

### Page 4 — Regional Dashboard
- **Filled Map** or **Azure Map** visual: `Customers[State]` (or City with lat/long) by `[Total Revenue]` — needs "India" as `Customers[Country]`, already present in the data
- Bar chart: `Customers[State]` by `[Total Revenue]` (Top 5 filter)
- Bar chart: `Customers[City]` by `[Total Revenue]`

### Page 5 — Sales Forecast
- Line chart: monthly `[Total Revenue]` by `Orders[Order_Date]`
- Turn on **Analytics pane → Forecast**: set forecast length to 6–12 periods, confidence interval 95%
- This uses Power BI's built-in exponential smoothing forecast — no extra data prep needed

## 5. Formatting notes
- Use a consistent theme: navy (#1E3A8A) primary, gray (#6B7280) secondary — matches the Excel workbook and Word report in this project.
- Currency format: `₹#,##0` (Indian Rupee); consider `₹#,##0,,"L"` for lakhs on card visuals given the scale of the numbers.
- Add a Year/Region/Segment slicer panel synced across all pages (`View → Sync slicers`).
