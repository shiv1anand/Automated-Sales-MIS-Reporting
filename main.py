"""Daily Sales MIS | Run this file with python main.py.

Keep .env next to main.py. The PostgreSQL view sales_data must already exist.
Install once with the following command in your terminal:
python -m pip install pandas numpy sqlalchemy psycopg2-binary python-dotenv XlsxWriter
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xlsxwriter
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine


# 1. Choose the date and create two output folders next to this script.
# This keeps the paths the same even when Windows Task Scheduler runs the file.
project = Path(__file__).resolve().parent
report_folder = project / "Reports"
powerbi_folder = project / "PowerBI"
report_folder.mkdir(exist_ok=True)
powerbi_folder.mkdir(exist_ok=True)

# Supply a sample date after main.py or use yesterday by default.
if len(sys.argv) > 1:
    report_date = pd.Timestamp(sys.argv[1]).normalize()
else:
    report_date = pd.Timestamp.today().normalize() - pd.Timedelta(days=1)


# 2. Read the PostgreSQL login details from .env.
# URL.create handles special characters in the password.
load_dotenv(project / ".env")
url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# The view already joins all six tables. Each row represents one order.
engine = create_engine(url)
df = pd.read_sql("SELECT * FROM sales_data", engine)
engine.dispose()
print("Rows loaded from PostgreSQL:", len(df))


# 3. Prepare dates and text for filtering and grouping.
# For example, " patna " and "Patna" should belong to the same city.
df["order_date"] = pd.to_datetime(df["order_date"]).dt.normalize()
df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.month_name()
df["day_name"] = df["order_date"].dt.day_name()

for col in ["city", "category", "status", "channel"]:
    df[col] = df[col].str.strip().str.title()

# Record missing payments before replacing missing amounts with zero.
# A blank payment ID still tells us that the payment record was missing.
df["payment_id"] = df["payment_id"].astype("Int64")
df["payment_status"] = np.where(df["payment_id"].isna(), "Missing", "Available")
df["paid"] = df["paid"].fillna(0)
df["refunded"] = df["refunded"].fillna(0)
df["method"] = df["method"].fillna("Unknown")

# Discount applies once to the whole order. Keep any difference for review.
df["calculated_amount"] = df["unit_price"] * df["qty"] - df["discount"]
df["amount_difference"] = (df["amount"] - df["calculated_amount"]).round(2)
print("Duplicate order IDs:", df["order_id"].duplicated().sum())
print("Orders with incorrect amounts:", (df["amount_difference"] != 0).sum())
print("Missing payments:", df["payment_id"].isna().sum())

# Only delivered orders earn revenue. Net payment is the cash left after refunds.
df["revenue"] = np.where(df["status"] == "Delivered", df["amount"], 0)
df["net_payment"] = df["paid"] - df["refunded"]


# 4. Match each order against its payment.
# A negative difference means too little was received. A positive one means
# too much was received. The last two rules handle more specific cases.
df["payment_difference"] = (df["net_payment"] - df["revenue"]).round(2)
df["reconciliation_status"] = "Matched"
df.loc[df["payment_difference"] < 0, "reconciliation_status"] = "Underpaid"
df.loc[df["payment_difference"] > 0, "reconciliation_status"] = "Overpaid"

refund_due = (df["status"] == "Returned") & (df["net_payment"] > 0)
df.loc[refund_due, "reconciliation_status"] = "Refund Pending"
df.loc[df["payment_id"].isna(), "reconciliation_status"] = "Missing Payment"
print("Payment checks for all source rows:")
print(df["reconciliation_status"].value_counts())

# Both files use the same cutoff. This excludes future sample orders.
historical_df = df[df["order_date"] <= report_date].copy()
daily_df = historical_df[historical_df["order_date"] == report_date].copy()

if daily_df.empty:
    raise ValueError(f"No orders for {report_date.date()}. Check the report date.")


# 5. Calculate the 13 daily KPIs. AOV uses only delivered orders.
# The three percentage rates use all orders placed on the selected day.
total_orders = daily_df["order_id"].nunique()
total_revenue = daily_df["revenue"].sum()
delivered = daily_df[daily_df["status"] == "Delivered"]
delivered_orders = len(delivered)
cancelled_orders = (daily_df["status"] == "Cancelled").sum()
returned_orders = (daily_df["status"] == "Returned").sum()

if total_orders != delivered_orders + cancelled_orders + returned_orders:
    raise ValueError("Check for duplicate IDs or unexpected order statuses.")

aov = round(total_revenue / delivered_orders, 2) if delivered_orders else 0
unsuccessful = daily_df["status"].isin(["Cancelled", "Returned"])

# Each dictionary entry becomes one row with a metric name and its value.
daily_metrics = {
    "Total Orders": total_orders,
    "Total Revenue": total_revenue,
    "Unique Customers": daily_df["customer_id"].nunique(),
    "Delivered Orders": delivered_orders,
    "Cancelled Orders": cancelled_orders,
    "Returned Orders": returned_orders,
    "Average Order Value": aov,
    "Cancellation Rate (%)": round(cancelled_orders / total_orders * 100, 2),
    "Return Rate (%)": round(returned_orders / total_orders * 100, 2),
    "Delivery Success Rate (%)": round(delivered_orders / total_orders * 100, 2),
    "Total Discount": delivered["discount"].sum(),
    "Units Sold": delivered["qty"].sum(),
    "Cancelled and Returned Value": daily_df.loc[unsuccessful, "amount"].sum()
}
summary = pd.DataFrame(daily_metrics.items(), columns=["Metrics", "Values"])


# 6. Reuse the same three calculations for different groups.
# reset_index turns the group names back into ordinary columns.
def sales_by(data, group):
    return data.groupby(group).agg(
        Total_Orders=("order_id", "nunique"),
        Total_Revenue=("revenue", "sum"),
        Unique_Customers=("customer_id", "nunique")
    ).reset_index()


city_report = sales_by(daily_df, "city").sort_values("Total_Revenue", ascending=False)
category_report = sales_by(daily_df, "category").sort_values("Total_Revenue", ascending=False)
channel_report = sales_by(daily_df, "channel").sort_values("Total_Revenue", ascending=False)

# Check that no revenue was lost when orders were grouped.
for report in [city_report, category_report, channel_report]:
    if round(report["Total_Revenue"].sum(), 2) != round(total_revenue, 2):
        raise ValueError("Grouped revenue does not match daily revenue.")

top_products = daily_df.groupby("product_name").agg(
    Total_Orders=("order_id", "nunique"),
    Total_Revenue=("revenue", "sum")
).reset_index().nlargest(10, "Total_Revenue")


# 7. Calculate month-to-date (MTD) and calendar year-to-date (YTD).
# historical_df already ends on the report date, so only a start date is needed.
month_start = report_date.replace(day=1)
year_start = report_date.replace(month=1, day=1)
mtd_df = historical_df[historical_df["order_date"] >= month_start]
ytd_df = historical_df[historical_df["order_date"] >= year_start]

# Compare the same number of days in both months. For example, on March 31
# in 2026 we compare March 1-28 with February 1-28. MTD still covers all 31 days.
previous_date = report_date - pd.DateOffset(months=1)
previous_start = previous_date.replace(day=1)
previous = historical_df[historical_df["order_date"].between(previous_start, previous_date)]
comparison_date = report_date.replace(day=previous_date.day)
current = mtd_df[mtd_df["order_date"] <= comparison_date]


# Leave growth blank when the prior period has no usable baseline.
def growth(current_value, previous_value):
    if previous_value == 0:
        return np.nan
    return round((current_value - previous_value) / previous_value * 100, 2)


previous_revenue = previous["revenue"].sum()
previous_orders = previous["order_id"].nunique()
growth_metrics = {
    "MTD Revenue": mtd_df["revenue"].sum(),
    "MTD Orders": mtd_df["order_id"].nunique(),
    "YTD Revenue": ytd_df["revenue"].sum(),
    "YTD Orders": ytd_df["order_id"].nunique(),
    "Previous MTD Revenue": previous_revenue,
    "Previous MTD Orders": previous_orders,
    "MoM Revenue Growth (%)": growth(current["revenue"].sum(), previous_revenue),
    "MoM Order Growth (%)": growth(current["order_id"].nunique(), previous_orders)
}
growth_summary = pd.DataFrame(growth_metrics.items(), columns=["Metrics", "Values"])

# cumsum adds each day's revenue to the previous total.
# Grouping by month or year restarts the total at the correct boundary.
daily_report = sales_by(historical_df, "order_date").sort_values("order_date")
dates = daily_report["order_date"]
daily_report["MTD_Revenue"] = daily_report.groupby(dates.dt.to_period("M"))["Total_Revenue"].cumsum()
daily_report["YTD_Revenue"] = daily_report.groupby(dates.dt.year)["Total_Revenue"].cumsum()

# shift(1) places last month's revenue beside the current month.
# Leave full-month growth blank for a month that has not finished.
monthly_report = sales_by(historical_df, ["year", "month", "month_name"])
monthly_report["Previous_Revenue"] = monthly_report["Total_Revenue"].shift(1)
prior = monthly_report["Previous_Revenue"].replace(0, np.nan)
monthly_report["MoM_Growth"] = ((monthly_report["Total_Revenue"] / prior - 1) * 100).round(2)
if not report_date.is_month_end:
    monthly_report.loc[monthly_report.index[-1], "MoM_Growth"] = np.nan


# 8. List every payment issue through the report date.
# The summary groups issues by type so you can see their financial impact.
exceptions = historical_df["reconciliation_status"] != "Matched"
exception_report = historical_df.loc[exceptions, [
    "order_id", "order_date", "customer_id", "city", "category", "status",
    "amount", "revenue", "paid", "refunded", "net_payment",
    "payment_difference", "reconciliation_status"
]]

reconciliation_summary = historical_df.groupby("reconciliation_status").agg(
    Total_Orders=("order_id", "nunique"),
    Expected_Revenue=("revenue", "sum"),
    Net_Payment=("net_payment", "sum"),
    Total_Difference=("payment_difference", "sum")
).reset_index()

checked = len(historical_df)
matched = (historical_df["reconciliation_status"] == "Matched").sum()
unmatched = len(exception_report)
if matched + unmatched != checked:
    raise ValueError("Reconciliation counts do not match the number of orders.")

# Absolute values prevent an overpayment from cancelling an underpayment.
difference = historical_df["payment_difference"]
recon_metrics = {
    "Total Orders Checked": checked,
    "Matched Orders": matched,
    "Unmatched Orders": unmatched,
    "Match Rate (%)": round(matched / checked * 100, 2),
    "Exception Rate (%)": round(unmatched / checked * 100, 2),
    "Total Absolute Discrepancy": difference.abs().sum(),
    "Net Payment Difference": difference.sum()
}
recon_kpi = pd.DataFrame(recon_metrics.items(), columns=["Metrics", "Values"])


# 9. Write the 12 Excel sheets. The dictionary pairs each sheet name with its data.
reports = {
    "KPI Summary": summary,
    "Growth Analysis": growth_summary,
    "City Report": city_report,
    "Category Report": category_report,
    "Channel Report": channel_report,
    "Top Products": top_products,
    "Daily Trend": daily_report,
    "Monthly Trend": monthly_report,
    "Reconciliation KPI": recon_kpi,
    "Reconciliation Summary": reconciliation_summary,
    "Exception Report": exception_report,
    "Daily Orders": daily_df
}

excel_path = report_folder / f"Sales_MIS_{report_date.date()}.xlsx"

# Write the headers exactly like any other row to avoid automatic header styles.
# Keep text as text, even if it looks like a formula or a web address.
options = {"strings_to_formulas": False, "strings_to_urls": False}
with xlsxwriter.Workbook(str(excel_path), options) as workbook:
    for sheet_name, data in reports.items():
        sheet = workbook.add_worksheet(sheet_name)
        sheet.write_row(0, 0, data.columns.tolist())

        # Excel dates normally require a number format. Use plain YYYY-MM-DD
        # text instead. The copy keeps the original DataFrame unchanged.
        plain = data.copy()
        if "order_date" in plain.columns:
            plain["order_date"] = plain["order_date"].dt.strftime("%Y-%m-%d")

        # None creates an empty cell. All other numeric values stay numeric.
        plain = plain.astype(object).where(plain.notna(), None)
        for row_number, row in enumerate(plain.itertuples(index=False, name=None), start=1):
            sheet.write_row(row_number, 0, row)


# 10. Export one cleaned row per order for Power BI, including payment checks.
# Reuse the same filename so the dashboard can refresh from the same path.
csv_path = powerbi_folder / "cleaned_sales.csv"
historical_df.to_csv(csv_path, index=False, encoding="utf-8-sig", date_format="%Y-%m-%d")

print("Report date:", report_date.date())
print("Daily orders:", total_orders)
print("Daily revenue:", total_revenue)
print("Payment issues through the report date:", unmatched)
print("Excel sheets:", len(reports))
print("Excel file:", excel_path)
print("Power BI rows:", len(historical_df))
print("Power BI file:", csv_path)
