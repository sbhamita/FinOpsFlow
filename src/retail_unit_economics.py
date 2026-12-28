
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