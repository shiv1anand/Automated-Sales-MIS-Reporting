# Automated Sales MIS & Payment Reconciliation

**Shivam Anand** · PostgreSQL · Python · Pandas · Excel · Power BI

A sales manager needs daily sales and growth figures. The finance team needs to know which orders require a payment review. This project produces both reports from the same order-level data.

[Sample workbook](Sample_Output/Sales_MIS_2026-12-23.xlsx) · [SQL view](SQL/02_sales_data.sql) · [Python pipeline](main.py)

## What the audit found

The synthetic 2026 dataset contains 100,000 orders across 20 cities and 8 categories. Of the 99,985 payment records, 45 have a value discrepancy. Another 15 orders have no payment record. A left join preserves all 60 exceptions for review.

The example below uses only orders through **23 December 2026**. The 274 orders placed on that day generated INR 744,826 in delivered revenue. The payment audit covers all 97,775 orders up to that date.

| Issue | Orders | Net payment minus revenue (INR) |
|---|---:|---:|
| Missing payment | 15 | -48,109 |
| Underpaid | 15 | -750 |
| Overpaid | 14 | +1,400 |
| Refund pending | 13 | +27,319 |
| Total | 57 | -20,140 |

The absolute discrepancy was INR 77,578. The smaller net difference hides offsetting amounts. Check missing payment IDs against source records before treating them as unpaid orders. Review the 13 pending refunds separately.

## Workflow

```mermaid
flowchart TD
    A[Orders and dimensions] --> B[PostgreSQL sales_data view]
    C[Payments] -->|Left join| B
    B --> D[Validate and reconcile orders]
    D --> E[Daily KPIs and trends]
    E --> F[Excel workbook]
    D --> G[Payment exceptions]
    G --> F
    D --> H[Cleaned CSV for Power BI]
```

## Run the example

1. Create an empty PostgreSQL practice database named sales_mis_advanced. Run SQL/01_tables.sql in that database. If the six tables and sales_data already exist, skip the import and run the checks directly.
2. In pgAdmin, import the matching CSVs from Dataset with Header enabled in this order — cities, categories, customers, products, orders, payments.
3. Run SQL/02_sales_data.sql, then SQL/03_checks.sql. Confirm one row per order.
4. Use Python 3.11 or 3.12. From the project folder in PowerShell, run the following commands. Fill in your local database login in .env before running Python.

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env here. Keep it private.
python main.py 2026-12-23
```

The script writes Reports/Sales_MIS_2026-12-23.xlsx and PowerBI/cleaned_sales.csv. Run **python main.py 2026-12-31** to audit all 100,000 orders. The CSV is replaced on each run. Run **python main.py** for yesterday, provided that date exists in the database. Dates outside the fixed sample require new transactions.

## Reporting logic

- One order contains one product with a quantity. The discount applies once per order. Revenue is the amount for delivered orders. AOV divides revenue by delivered orders.
- Daily KPIs and breakdowns use the chosen date. Trends and reconciliation include history through that date. Status represents a final snapshot by order date, so the files do not reconstruct settlement timing.
- MTD and calendar YTD are inclusive. Growth Analysis compares equal elapsed days. Monthly Trend leaves unfinished months blank for full-month growth.
- Excel contains plain headers and values. Dates are ISO text. The cleaned CSV retains payment IDs, variance and issue labels.
- Power BI uses three pages covering executive KPIs, sales growth and payment reconciliation. See [dashboard setup](PowerBI/README.md). Windows Task Scheduler can launch main.py independently of Power BI refresh.
