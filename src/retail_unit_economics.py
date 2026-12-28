
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# STEP 1: DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

RETAIL_FILE = PROCESSED_DIR / "retail_clean.csv"

# --------------------------------------------------
# STEP 2: CHECK WHETHER THE FILE EXISTS
# --------------------------------------------------

if not RETAIL_FILE.exists():
    raise FileNotFoundError(
        f"Retail dataset not found: {RETAIL_FILE}"
    )

# --------------------------------------------------
# STEP 3: LOAD THE CLEANED RETAIL DATASET
# --------------------------------------------------

df = pd.read_csv(RETAIL_FILE)

print("\n========== RETAIL DATASET VALIDATION ==========")

print("\nDataset Shape:")
print(df.shape)

print("\nDataset Columns:")
print(df.columns.tolist())

# --------------------------------------------------
# STEP 4: CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
    "LineRevenue",
    "IsCancelled",
    "IsReturn",
    "IsValidPositiveSale"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("\nAll required columns are available.")

# --------------------------------------------------
# STEP 5: CONVERT NUMERIC COLUMNS
# --------------------------------------------------

numeric_columns = [
    "Quantity",
    "UnitPrice",
    "LineRevenue"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# --------------------------------------------------
# STEP 6: CONVERT DATE COLUMN
# --------------------------------------------------

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# --------------------------------------------------
# STEP 7: VALIDATE TRANSACTION FLAGS
# --------------------------------------------------

print("\nCancelled Transaction Distribution:")
print(df["IsCancelled"].value_counts(dropna=False))

print("\nReturn Transaction Distribution:")
print(df["IsReturn"].value_counts(dropna=False))

print("\nValid Positive Sale Distribution:")
print(
    df["IsValidPositiveSale"].value_counts(
        dropna=False
    )
)

# --------------------------------------------------
# STEP 8: CHECK DATA QUALITY
# --------------------------------------------------

print("\nMissing Values:")
print(df[required_columns].isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

# --------------------------------------------------
# STEP 9: DISPLAY TRANSACTION SUMMARY
# --------------------------------------------------

print("\n========== TRANSACTION SUMMARY ==========")

print("Total Records:", len(df))

print(
    "Valid Sales:",
    (df["IsValidPositiveSale"] == True).sum()
)

print(
    "Cancelled Records:",
    (df["IsCancelled"] == True).sum()
)

print(
    "Return Records (excluding cancellations):",
    (
        (df["IsReturn"] == True) &
        (df["IsCancelled"] == False)
    ).sum()
)

print(
    "Unique Invoices:",
    df["InvoiceNo"].nunique()
)

print(
    "Identified Customers:",
    df["CustomerID"].nunique()
)

print("\nRetail dataset validation completed successfully.")


# --------------------------------------------------
# STEP 10: SEPARATE SALES, RETURNS AND CANCELLATIONS
# --------------------------------------------------

# Normal sales only
sales_df = df[
    df["IsValidPositiveSale"] == True
].copy()

# Returns excluding cancelled transactions
returns_df = df[
    (df["IsReturn"] == True) &
    (df["IsCancelled"] == False)
].copy()

# Cancelled transactions
cancelled_df = df[
    df["IsCancelled"] == True
].copy()

print("\n========== RETAIL UNIT ECONOMICS ==========")


# --------------------------------------------------
# RETURN REVENUE INVESTIGATION
# --------------------------------------------------

print("\n========== RETURN REVENUE INVESTIGATION ==========")

print("\nReturn Unit Price Statistics:")
print(returns_df["UnitPrice"].describe())

print("\nReturn Line Revenue Statistics:")
print(returns_df["LineRevenue"].describe())

print(
    "\nReturn records with non-zero UnitPrice:",
    (returns_df["UnitPrice"] != 0).sum()
)

print(
    "Return records with non-zero LineRevenue:",
    (returns_df["LineRevenue"] != 0).sum()
)

print(
    "\nTotal Return UnitPrice:",
    returns_df["UnitPrice"].sum()
)

print(
    "Total Signed Return Revenue:",
    returns_df["LineRevenue"].sum()
)

print("\nSample Return Transactions:")

print(
    returns_df[
        [
            "InvoiceNo",
            "StockCode",
            "Description",
            "Quantity",
            "UnitPrice",
            "LineRevenue",
            "CustomerID"
        ]
    ].head(20).to_string(index=False)
)

# --------------------------------------------------
# STEP 11: CALCULATE OVERALL SALES METRICS
# --------------------------------------------------

total_sales_revenue = sales_df["LineRevenue"].sum()

total_sales_quantity = sales_df["Quantity"].sum()

total_sales_invoices = sales_df["InvoiceNo"].nunique()

total_customers = sales_df["CustomerID"].nunique()

# Average Order Value
average_order_value = (
    total_sales_revenue / total_sales_invoices
    if total_sales_invoices > 0 else 0
)

# Average Selling Price
average_selling_price = (
    total_sales_revenue / total_sales_quantity
    if total_sales_quantity > 0 else 0
)

# Average Revenue Per Identified Customer
# average_revenue_per_customer = (
#     total_sales_revenue / total_customers
#     if total_customers > 0 else 0
# )
customer_sales_df = sales_df[
    sales_df["CustomerID"].notna()
].copy()
identified_customer_revenue = (
    customer_sales_df["LineRevenue"].sum()
)

average_revenue_per_customer = (
    identified_customer_revenue / total_customers
    if total_customers > 0 else 0
)

print("\n--- OVERALL SALES METRICS ---")

print(f"Total Sales Revenue: £{total_sales_revenue:,.2f}")
print(f"Total Sales Quantity: {total_sales_quantity:,.0f}")
print(f"Total Sales Invoices: {total_sales_invoices:,}")
print(f"Identified Customers: {total_customers:,}")

print(f"Average Order Value: £{average_order_value:,.2f}")
print(f"Average Selling Price: £{average_selling_price:,.2f}")
print(
    "Average Revenue Per Identified Customer: "
    f"£{average_revenue_per_customer:,.2f}"
)

# --------------------------------------------------
# STEP 12: CALCULATE RETURN METRICS
# --------------------------------------------------

return_records = len(returns_df)

# Returns are negative quantities.
# Convert their total to a positive magnitude for reporting.
returned_quantity = abs(returns_df["Quantity"].sum())

# return_value = returns_df["LineRevenue"].sum()

# # Absolute value makes the returned revenue easier to interpret.
# returned_revenue_value = abs(return_value)

# Monetary return value cannot be calculated because
# all identified return records have zero UnitPrice.

return_value = None
returned_revenue_value = None

# This is a record-level incidence proxy, not a matched-order
# return rate.
return_line_incidence = (
    return_records / len(sales_df) * 100
    if len(sales_df) > 0 else 0
)

# Quantity-based return rate
quantity_return_rate = (
    returned_quantity / total_sales_quantity * 100
    if total_sales_quantity > 0 else 0
)

print("\n--- RETURN METRICS ---")

print(f"Return Records: {return_records:,}")
print(f"Returned Quantity: {returned_quantity:,.0f}")
print("Returned Revenue Value: Not Available")
print("Signed Return Revenue: Not Available")
print(
    "Reason: All return records have zero UnitPrice "
    "and zero LineRevenue."
)
# print(f"Returned Revenue Value: £{returned_revenue_value:,.2f}")
# print(f"Signed Return Revenue: £{return_value:,.2f}")

print(
    f"Return Line Incidence Proxy: "
    f"{return_line_incidence:.2f}%"
)

print(f"Quantity-Based Return Rate: {quantity_return_rate:.2f}%")

# --------------------------------------------------
# STEP 13: CALCULATE CANCELLATION METRICS
# --------------------------------------------------

total_unique_invoices = df["InvoiceNo"].nunique()

cancelled_invoices = cancelled_df["InvoiceNo"].nunique()

cancellation_rate = (
    cancelled_invoices / total_unique_invoices * 100
    if total_unique_invoices > 0 else 0
)

print("\n--- CANCELLATION METRICS ---")

print(f"Cancelled Records: {len(cancelled_df):,}")
print(f"Cancelled Invoices: {cancelled_invoices:,}")
print(f"Total Unique Invoices: {total_unique_invoices:,}")
print(f"Cancellation Rate: {cancellation_rate:.2f}%")

# --------------------------------------------------
# STEP 14: PRODUCT-WISE REVENUE
# --------------------------------------------------

product_summary = (
    sales_df.groupby(
        ["StockCode", "Description"],
        dropna=False
    )
    .agg(
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("LineRevenue", "sum"),
        Total_Sales_Records=("InvoiceNo", "size"),
        Unique_Invoices=("InvoiceNo", "nunique")
    )
    .reset_index()
    .sort_values(
        by="Total_Revenue",
        ascending=False
    )
)

print("\n--- TOP 10 PRODUCTS BY REVENUE ---")

print(
    product_summary.head(10)
    .round(2)
    .to_string(index=False)
)

# --------------------------------------------------
# STEP 15: CUSTOMER-WISE REVENUE
# --------------------------------------------------



customer_summary = (
    customer_sales_df.groupby("CustomerID")
    .agg(
        Total_Revenue=("LineRevenue", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Invoices=("InvoiceNo", "nunique")
    )
    .reset_index()
    .sort_values(
        by="Total_Revenue",
        ascending=False
    )
)

print("\n--- TOP 10 CUSTOMERS BY REVENUE ---")

print(
    customer_summary.head(10)
    .round(2)
    .to_string(index=False)
)

# --------------------------------------------------
# STEP 16: COUNTRY-WISE REVENUE
# --------------------------------------------------

country_summary = (
    sales_df.groupby("Country")
    .agg(
        Total_Revenue=("LineRevenue", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Invoices=("InvoiceNo", "nunique"),
        Total_Customers=("CustomerID", "nunique")
    )
    .reset_index()
    .sort_values(
        by="Total_Revenue",
        ascending=False
    )
)

print("\n--- TOP 10 COUNTRIES BY REVENUE ---")

print(
    country_summary.head(10)
    .round(2)
    .to_string(index=False)
)

# --------------------------------------------------
# STEP 17: MONTHLY REVENUE
# --------------------------------------------------

sales_df["InvoiceMonth"] = (
    sales_df["InvoiceDate"].dt.to_period("M").astype(str)
)

monthly_summary = (
    sales_df.groupby("InvoiceMonth")
    .agg(
        Total_Revenue=("LineRevenue", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Invoices=("InvoiceNo", "nunique")
    )
    .reset_index()
    .sort_values("InvoiceMonth")
)

print("\n--- MONTHLY RETAIL REVENUE ---")

print(
    monthly_summary.round(2).to_string(index=False)
)

# --------------------------------------------------
# STEP 18: SAVE REPORTS
# --------------------------------------------------

REPORT_DIR = BASE_DIR / "reports" / "unit_economics"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

overall_summary = pd.DataFrame([{
    "Currency": "GBP",
    "Total_Sales_Revenue": total_sales_revenue,
    "Total_Sales_Quantity": total_sales_quantity,
    "Total_Sales_Invoices": total_sales_invoices,
    "Identified_Customers": total_customers,
    "Average_Order_Value": average_order_value,
    "Average_Selling_Price": average_selling_price,
    "Average_Revenue_Per_Identified_Customer": average_revenue_per_customer,
    "Return_Records": return_records,
    "Returned_Quantity": returned_quantity,
    "Returned_Revenue_Value": returned_revenue_value,
    "Return_Line_Incidence_Proxy_Percentage": return_line_incidence,
    "Quantity_Based_Return_Rate_Percentage": quantity_return_rate,
    "Cancelled_Invoices": cancelled_invoices,
    "Total_Unique_Invoices": total_unique_invoices,
    "Cancellation_Rate_Percentage": cancellation_rate
}])

overall_summary.to_csv(
    REPORT_DIR / "retail_overall_unit_economics.csv",
    index=False
)

product_summary.to_csv(
    REPORT_DIR / "retail_product_unit_economics.csv",
    index=False
)

customer_summary.to_csv(
    REPORT_DIR / "retail_customer_unit_economics.csv",
    index=False
)

country_summary.to_csv(
    REPORT_DIR / "retail_country_unit_economics.csv",
    index=False
)

monthly_summary.to_csv(
    REPORT_DIR / "retail_monthly_unit_economics.csv",
    index=False
)

print("\n========== REPORTS GENERATED ==========")

print("Reports saved to:", REPORT_DIR)

print("\nRETAIL UNIT ECONOMICS ANALYSIS COMPLETED!")