from pathlib import Path
import json
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "dataset" / "raw"
PROCESSED_DIR = BASE_DIR / "dataset" / "processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FOCUS_FILE = RAW_DIR / "focus_sample.csv"
RETAIL_FILE = RAW_DIR / "Online Retail.xlsx"


# --------------------------------------------------
# 2. CLEANING REPORT
# --------------------------------------------------

cleaning_report = {}


# --------------------------------------------------
# 3. CLEAN FOCUS CLOUD DATA
# --------------------------------------------------

def clean_focus_data():

    print("\nCleaning FOCUS Cloud Dataset...")

    df = pd.read_csv(FOCUS_FILE)

    original_rows = len(df)
    original_columns = len(df.columns)

    # Remove columns that contain no values at all.
    # We preserve the original raw file separately.
    empty_columns = df.columns[df.isna().all()].tolist()
    df = df.drop(columns=empty_columns)

    # Convert billing and charge period columns to datetime.
    date_columns = [
        "BillingPeriodStart",
        "BillingPeriodEnd",
        "ChargePeriodStart",
        "ChargePeriodEnd"
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce",
                utc=True
            )

    # Convert important cost and usage fields to numeric.
    numeric_columns = [
        "BilledCost",
        "EffectiveCost",
        "ContractedCost",
        "ContractedUnitPrice",
        "ListCost",
        "ListUnitPrice",
        "ConsumedQuantity",
        "PricingQuantity"
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Check negative costs. Do not delete them.
    negative_billed_costs = int(
        (df["BilledCost"] < 0).sum()
    )

    negative_effective_costs = int(
        (df["EffectiveCost"] < 0).sum()
    )

    # Add a flag for records containing negative billing values.
    df["HasNegativeCost"] = (
        (df["BilledCost"] < 0) |
        (df["EffectiveCost"] < 0)
    )

    # Save cleaned data.
    output_file = PROCESSED_DIR / "focus_clean.csv"
    df.to_csv(output_file, index=False)

    cleaning_report["focus"] = {
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "original_columns": original_columns,
        "cleaned_columns": len(df.columns),
        "empty_columns_removed": empty_columns,
        "negative_billed_cost_records": negative_billed_costs,
        "negative_effective_cost_records": negative_effective_costs,
        "remaining_missing_values": {
            column: int(count)
            for column, count in df.isna().sum().items()
            if count > 0
        }
    }

    print("FOCUS cleaning completed.")
    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))
    print("Empty columns removed:", empty_columns)
    print("Negative billed cost records:", negative_billed_costs)
    print("Saved:", output_file)

    return df


# --------------------------------------------------
# 4. CLEAN UCI ONLINE RETAIL DATA
# --------------------------------------------------

def clean_retail_data():

    print("\nCleaning UCI Online Retail Dataset...")

    df = pd.read_excel(
        RETAIL_FILE,
        sheet_name="Online Retail"
    )

    original_rows = len(df)

    # Remove exact duplicate records.
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Convert InvoiceDate to datetime.
    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    # Convert numerical columns.
    df["Quantity"] = pd.to_numeric(
        df["Quantity"],
        errors="coerce"
    )

    df["UnitPrice"] = pd.to_numeric(
        df["UnitPrice"],
        errors="coerce"
    )

    # Identify cancelled invoices.
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()

    df["IsCancelled"] = (
        df["InvoiceNo"].str.upper().str.startswith("C")
    )

    # Identify records with negative quantities.
    df["IsReturn"] = df["Quantity"] < 0

    # Calculate revenue for each transaction line.
    # Negative quantities will produce negative revenue.
    df["LineRevenue"] = (
        df["Quantity"] * df["UnitPrice"]
    )

    # Flag records that need review.
    df["NeedsReview"] = (
        df["Quantity"].isna() |
        df["UnitPrice"].isna() |
        (df["UnitPrice"] <= 0) |
        (df["Quantity"] == 0) |
        df["InvoiceDate"].isna()
    )

    # Identify records suitable for basic positive sales analysis.
    # This is a flag, not a deletion rule.
    df["IsValidPositiveSale"] = (
        (~df["IsCancelled"]) &
        (~df["IsReturn"]) &
        (df["Quantity"] > 0) &
        (df["UnitPrice"] > 0) &
        df["InvoiceDate"].notna()
    )

    # Missing CustomerID and Description are retained.
    # They are not automatically filled with fabricated values.

    output_file = PROCESSED_DIR / "retail_clean.csv"
    df.to_csv(output_file, index=False)

    cleaning_report["retail"] = {
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": duplicate_count,
        "missing_customer_ids": int(
            df["CustomerID"].isna().sum()
        ),
        "missing_descriptions": int(
            df["Description"].isna().sum()
        ),
        "cancelled_invoice_records": int(
            df["IsCancelled"].sum()
        ),
        "negative_quantity_records": int(
            df["IsReturn"].sum()
        ),
        "zero_or_negative_price_records": int(
            (df["UnitPrice"] <= 0).sum()
        ),
        "positive_sales_records": int(
            df["IsValidPositiveSale"].sum()
        ),
        "remaining_missing_values": {
            column: int(count)
            for column, count in df.isna().sum().items()
            if count > 0
        }
    }

    print("Retail cleaning completed.")
    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))
    print("Duplicates removed:", duplicate_count)
    print("Cancelled invoice records:", int(df["IsCancelled"].sum()))
    print("Return records:", int(df["IsReturn"].sum()))
    print("Saved:", output_file)

    return df


# --------------------------------------------------
# 5. SAVE CLEANING REPORT
# --------------------------------------------------

def save_cleaning_report():

    report_file = REPORT_DIR / "cleaning_report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(
            cleaning_report,
            file,
            indent=4,
            default=str
        )

    print("\nCleaning report saved:", report_file)


# --------------------------------------------------
# 6. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    focus_df = clean_focus_data()

    retail_df = clean_retail_data()

    save_cleaning_report()

    print("\n================================")
    print("PHASE 2 DATA CLEANING COMPLETED")
    print("================================")
