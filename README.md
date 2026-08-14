# Business Intelligence Platform for Retail Sales & Customer Insights

End-to-end retail analytics project: synthetic dataset generation → data cleaning → EDA →
KPI dashboard → SQL analysis → Power BI setup → advanced analytics (RFM/ABC/Pareto/Cohort/
Basket) → Python visualizations → business recommendations.

## Folder structure

```
project/
├── README.md                          this file
├── data/
│   ├── customers_raw.csv              4,025 rows (incl. dupes/dirty data)
│   ├── products_raw.csv               297 rows (incl. dirty data)
│   ├── orders_raw.csv                 72,150 rows (incl. dupes/dirty data)
│   ├── customers_clean.csv            4,000 rows, cleaned (Phase 1)
│   ├── products_clean.csv             297 rows, cleaned (Phase 1)
│   ├── orders_clean.csv               72,000 rows, cleaned (Phase 1)
│   └── master_table.csv               denormalized fact+dims join, used for EDA/analytics
├── sql/
│   └── phase4_sql_analysis.sql        35 queries: joins, CTEs, window functions, subqueries
├── scripts/                           reproducible pipeline, run in order 01→08
│   ├── 01_generate_data.py            synthetic dataset generator
│   ├── 02_clean_and_eda.py            Phase 1 cleaning + Phase 2 EDA charts
│   ├── 03_build_sql_db.py             loads cleaned data into SQLite (outputs/retail.db)
│   ├── 04_run_sql_queries.py          executes all 35 SQL queries, saves results
│   ├── 05_kpi_and_advanced_analytics.py   Phase 3 KPIs + Phase 6 RFM/ABC/Pareto/Cohort/Basket
│   ├── 06_more_visualizations.py      Phase 7 remaining chart types
│   ├── 07_build_excel_workbook.py     builds Retail_BI_Workbook.xlsx (formula-driven)
│   └── 08_build_report.js             builds the Word business report
├── charts/                            23 PNG visualizations (Phases 2, 6, 7)
├── outputs/
│   ├── retail.db                      SQLite database (customers, products, orders)
│   ├── phase1_cleaning_log.txt        every cleaning action taken, with row counts
│   ├── phase4_sql_results.txt         output of all 35 SQL queries
│   ├── kpi_summary.csv                Phase 3 KPI values
│   ├── rfm_analysis.csv               Phase 6 RFM scores & segments, per customer
│   ├── abc_analysis.csv               Phase 6 ABC classification, per product
│   ├── cohort_retention.csv           Phase 6 monthly cohort retention matrix
│   ├── basket_analysis.csv            Phase 6 top 20 co-purchased product pairs
│   ├── pareto_summary.txt             Phase 6 Pareto headline stat
│   ├── loss_making_products.csv       products with negative total profit
│   ├── city_revenue.csv / state_revenue.csv / category_sales.csv
│   └── Retail_BI_Workbook.xlsx        Excel dashboard — formulas, pivot-ready tables
└── reports/
    ├── Retail_BI_Business_Report.docx  12-page executive report with recommendations
    └── Power_BI_Setup_Guide.md         data model, DAX measures, page-by-page build guide
```

## How the phases map to files

| Phase | Deliverable |
|---|---|
| 1. Data Cleaning | `data/*_clean.csv`, `outputs/phase1_cleaning_log.txt` |
| 2. EDA | `charts/01–09*.png` |
| 3. KPI Dashboard | `outputs/kpi_summary.csv`, `Retail_BI_Workbook.xlsx` (KPI_Dashboard sheet) |
| 4. SQL Analysis | `sql/phase4_sql_analysis.sql`, `outputs/phase4_sql_results.txt`, `outputs/retail.db` |
| 5. Power BI Dashboard | `reports/Power_BI_Setup_Guide.md` + `Retail_BI_Workbook.xlsx` as the data source |
| 6. Advanced Analytics | `outputs/rfm_analysis.csv`, `abc_analysis.csv`, `cohort_retention.csv`, `basket_analysis.csv`, `charts/10–13*.png` |
| 7. Python Visualizations | `charts/14–23*.png` (donut, scatter, box, heatmap, correlation, pair plot, treemap, sunburst, waterfall, funnel) |
| 8. Business Recommendations | `reports/Retail_BI_Business_Report.docx`, Section 8 |

## Reproducing the pipeline

```bash
cd scripts
python3 01_generate_data.py
python3 02_clean_and_eda.py
python3 03_build_sql_db.py
python3 04_run_sql_queries.py
python3 05_kpi_and_advanced_analytics.py
python3 06_more_visualizations.py
python3 07_build_excel_workbook.py
node    08_build_report.js
```

## Headline results (see the Business Report for full detail)

- **Total Revenue:** ₹187.3 Cr | **Total Profit:** ₹36.2 Cr | **Margin:** 19.3%
- **2024 revenue fell ~33%** vs. 2023 — the top issue addressed in the recommendations
- **28 of 297 products (Class A)** generate 69.8% of revenue
- **1,088 customers** have lapsed into the RFM "Lost" segment — the priority retention target
- **10 products** are net loss-makers and are flagged for repricing or discontinuation
