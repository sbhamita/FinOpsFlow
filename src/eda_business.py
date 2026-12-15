
# ==================================================
# EXPLORATORY DATA ANALYSIS
# UCI ONLINE RETAIL BUSINESS DATASET
# ==================================================

# STEP 1: IMPORT REQUIRED LIBRARIES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json

from pathlib import Path


# ==================================================
# STEP 2: DEFINE PROJECT DIRECTORIES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

VISUALIZATION_DIR = BASE_DIR / "visualizations"

REPORT_DIR = BASE_DIR / "reports"

VISUALIZATION_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

RETAIL_FILE = PROCESSED_DIR / "retail_clean.csv"


# ==================================================
# STEP 3: LOAD CLEANED RETAIL DATASET
# ==================================================

if not RETAIL_FILE.exists():
    raise FileNotFoundError(
        f"Retail dataset not found: {RETAIL_FILE}"
    )

df = pd.read_csv(RETAIL_FILE)

# Convert InvoiceDate into datetime format

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# Ensure numeric columns have correct data types

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["UnitPrice"] = pd.to_numeric(
    df["UnitPrice"],
    errors="coerce"
)

df["LineRevenue"] = pd.to_numeric(
    df["LineRevenue"],
    errors="coerce"
)

# Ensure classification columns are Boolean

for column in [
    "IsCancelled",
    "IsReturn",
    "IsValidPositiveSale"
]:
    df[column] = df[column].astype(bool)


# ==================================================
# STEP 4: DISPLAY BASIC DATASET INFORMATION
# ==================================================

print("\n====================================")
print("UCI ONLINE RETAIL BUSINESS ANALYSIS")
print("====================================")

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst Five Records:")
print(df.head())

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())


# ==================================================
# STEP 5: SEPARATE SALES, RETURNS AND CANCELLATIONS
# ==================================================

# Positive sales records suitable for sales analysis

sales_df = df[
    df["IsValidPositiveSale"]
].copy()

# Negative quantity records that are not cancelled invoices

returns_df = df[
    (~df["IsCancelled"]) &
    (df["IsReturn"])
].copy()

# Cancelled invoice records

cancelled_df = df[
    df["IsCancelled"]
].copy()


# ==================================================
# STEP 6: OVERALL REVENUE ANALYSIS
# ==================================================

print("\n====================================")
print("OVERALL REVENUE ANALYSIS")
print("====================================")

# Total revenue from valid positive sales

gross_revenue = sales_df["LineRevenue"].sum()

# Returns are represented by negative LineRevenue

total_return_value = returns_df["LineRevenue"].sum()

# Net revenue after subtracting recorded returns

net_revenue = gross_revenue + total_return_value

total_sales_records = len(sales_df)

total_return_records = len(returns_df)

total_cancelled_records = len(cancelled_df)

total_customers = sales_df["CustomerID"].nunique()

total_orders = sales_df["InvoiceNo"].nunique()

print("\nGross Sales Revenue (GBP):", round(gross_revenue, 2))

print("Return Value (GBP):", round(total_return_value, 2))

print("Net Revenue After Returns (GBP):", round(net_revenue, 2))

print("Valid Sales Records:", total_sales_records)

print("Return Records:", total_return_records)

print("Cancelled Invoice Records:", total_cancelled_records)

print("Unique Identified Customers:", total_customers)

print("Unique Sales Invoices:", total_orders)


# ==================================================
# STEP 7: MONTHLY REVENUE ANALYSIS
# ==================================================

print("\n====================================")
print("MONTHLY REVENUE ANALYSIS")
print("====================================")

monthly_sales = sales_df.dropna(
    subset=["InvoiceDate"]
).copy()

monthly_sales["Month"] = (
    monthly_sales["InvoiceDate"].dt.to_period("M")
)

monthly_revenue = (
    monthly_sales.groupby("Month", as_index=False)
    .agg(
        TotalRevenue=("LineRevenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalCustomers=("CustomerID", "nunique"),
        TotalSalesRecords=("InvoiceNo", "count")
    )
)

monthly_revenue["Month"] = (
    monthly_revenue["Month"].astype(str)
)

print(monthly_revenue.to_string(index=False))


# ==================================================
# STEP 8: TOP 10 PRODUCTS BY REVENUE
# ==================================================

print("\n====================================")
print("TOP 10 PRODUCTS BY REVENUE")
print("====================================")

product_sales = sales_df.copy()

product_sales["Description"] = (
    product_sales["Description"].fillna("Unknown Product")
)

top_products = (
    product_sales.groupby("Description", as_index=False)
    .agg(
        TotalRevenue=("LineRevenue", "sum"),
        TotalQuantitySold=("Quantity", "sum"),
        TotalOrders=("InvoiceNo", "nunique")
    )
    .sort_values(
        by="TotalRevenue",
        ascending=False
    )
    .head(10)
)

print(top_products.to_string(index=False))


# ==================================================
# STEP 9: COUNTRY-WISE REVENUE ANALYSIS
# ==================================================

print("\n====================================")
print("COUNTRY-WISE REVENUE ANALYSIS")
print("====================================")

country_revenue = (
    sales_df.groupby("Country", as_index=False)
    .agg(
        TotalRevenue=("LineRevenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalCustomers=("CustomerID", "nunique")
    )
    .sort_values(
        by="TotalRevenue",
        ascending=False
    )
)

print("\nTop 10 Countries by Revenue:")

print(
    country_revenue.head(10).to_string(index=False)
)


# ==================================================
# STEP 10: CUSTOMER PURCHASING ANALYSIS
# ==================================================

print("\n====================================")
print("CUSTOMER PURCHASING ANALYSIS")
print("====================================")

# Customer-level analysis excludes missing CustomerID values

customer_sales = sales_df.dropna(
    subset=["CustomerID"]
).copy()

customer_summary = (
    customer_sales.groupby("CustomerID", as_index=False)
    .agg(
        TotalRevenue=("LineRevenue", "sum"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalQuantity=("Quantity", "sum")
    )
    .sort_values(
        by="TotalRevenue",
        ascending=False
    )
)

print("\nTop 10 Customers by Revenue:")

print(
    customer_summary.head(10).to_string(index=False)
)


# ==================================================
# STEP 11: RETURNS AND CANCELLATIONS ANALYSIS
# ==================================================

print("\n====================================")
print("RETURNS AND CANCELLATIONS ANALYSIS")
print("====================================")

print("Total Return Records:", len(returns_df))

print("Total Cancelled Records:", len(cancelled_df))

print(
    "Total Return Value (GBP):",
    round(total_return_value, 2)
)

print(
    "Cancelled Invoice Numbers:",
    cancelled_df["InvoiceNo"].nunique()
)


