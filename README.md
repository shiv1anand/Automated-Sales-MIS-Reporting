# Automated Sales MIS & Payment Reconciliation

## About the Project

I created this project to understand how daily sales reporting 
and payment reconciliation can be automated using SQL, Python, 
Excel and Power BI.

The main purpose of this project is to reduce manual reporting 
work, track sales performance and identify payment mismatches.

I used a sample e-commerce dataset containing 100,000 orders 
to perform this analysis.

## Tools and Technologies Used

- PostgreSQL
- Python
- Pandas
- NumPy
- SQLAlchemy
- XlsxWriter
- Microsoft Excel
- Power BI
- DAX

## Dataset Information

The dataset contains 6 related tables.

| Table | Total Records |
|---|---:|
| Orders | 100,000 |
| Customers | 20,000 |
| Products | 120 |
| Categories | 8 |
| Cities | 20 |
| Payments | 99,985 |

The dataset is synthetically generated for learning and 
practice purposes.

## Project Steps

### 1. Database Creation

- Created 6 tables in PostgreSQL.
- Defined primary keys and foreign keys.
- Imported CSV files into PostgreSQL.
- Used SQL joins to combine multiple tables.
- Created a SQL View named sales_data.

### 2. Data Extraction and Cleaning

- Connected PostgreSQL with Python using SQLAlchemy.
- Extracted data using Pandas.
- Checked missing values and duplicate records.
- Corrected data types and cleaned text columns.
- Validated order amounts and calculated revenue.

### 3. Sales Analysis

Calculated the following business KPIs:

- Total Revenue
- Total Orders
- Unique Customers
- Average Order Value (AOV)
- Delivered Orders
- Cancelled Orders
- Returned Orders
- Cancellation Rate
- Return Rate
- Total Discount
- Total Units Sold

### 4. Sales Growth Analysis

- Month-to-Date (MTD) Revenue
- Year-to-Date (YTD) Revenue
- Month-over-Month (MoM) Growth
- Previous Month Revenue
- Monthly Sales Trends
- Cumulative Revenue

### 5. Payment Reconciliation

Compared expected revenue with actual payments to identify 
payment differences.

The following payment issues were identified across the 
complete dataset.

| Payment Status | Total Orders |
|---|---:|
| Matched | 99,940 |
| Missing Payment | 15 |
| Underpaid | 15 |
| Overpaid | 15 |
| Refund Pending | 15 |

- Total Payment Discrepancies: 60
- Payment Match Rate: 99.94%
- Exception Rate: 0.06%

### 6. Automated Excel Reporting

Used Python and XlsxWriter to automatically generate an 
Excel report containing 12 worksheets.

1. KPI Summary
2. Growth Analysis
3. City Report
4. Category Report
5. Channel Report
6. Top Products
7. Daily Trend
8. Monthly Trend
9. Reconciliation KPI
10. Reconciliation Summary
11. Exception Report
12. Daily Orders

The Excel report is saved automatically with a date-based 
file name.

### 7. Power BI Dashboard

Created an interactive Power BI dashboard with three pages.

- Executive Sales Overview
- Sales Growth and Performance Analysis
- Payment Reconciliation Analysis

Used DAX measures, slicers, charts and KPI cards to 
analyse business performance.

The cleaned CSV file is updated whenever the Python script 
runs and can be refreshed in Power BI.

## Dashboard Preview

### Executive Sales Overview

![Sales Overview](PowerBI/overview.png)

### Sales Growth Analysis

![Growth Analysis](PowerBI/growth.png)

### Payment Reconciliation

![Reconciliation](PowerBI/reconciliation.png)

## Project Workflow

PostgreSQL → SQL View → Python → Data Cleaning → 
Data Analysis → Payment Reconciliation → Excel Reports 
and Power BI Dashboard

## Key Findings

- Analysed 100,000 orders across 20 cities and 8 categories.
- Total sales revenue was approximately ₹23.17 crore.
- Identified 60 payment discrepancies.
- Achieved a payment matching rate of 99.94% in the sample data.
- Generated 12 Excel worksheets automatically using Python.

## How to Run This Project

1. Download or clone this repository.
2. Create a PostgreSQL database.
3. Create tables using the SQL scripts.
4. Import the CSV datasets.
5. Create the sales_data view.
6. Install the required Python libraries.

```bash
pip install -r requirements.txt
```

7. Create a .env file and add database credentials.
8. Run the Python script.

```bash
python main.py 2026-12-23
```

9. Check the generated Excel report in the Reports folder.
10. Connect the cleaned CSV file to Power BI.

To analyse the complete dataset, use 2026-12-31 as 
the report date.

## What I Learned

During this project, I learned how to:

- Connect Python with PostgreSQL.
- Work with multiple related tables using SQL joins.
- Clean and analyse large datasets using Pandas.
- Calculate business KPIs and sales growth.
- Perform payment reconciliation.
- Automate Excel reporting using Python.
- Build interactive Power BI dashboards.
- Integrate multiple data analytics tools into one project.

## Future Improvements

- Automatic email delivery
- Error handling and logging
- Scheduled report generation
- Power BI scheduled refresh

## Author

Shivam Anand
