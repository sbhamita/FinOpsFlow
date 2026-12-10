import pandas as pd
from pathlib import Path

# ------------------------------------------------
# PROJECT PATHS
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset" / "raw"

FOCUS_FILE = DATASET_DIR / "focus_sample.csv"

# ------------------------------------------------
# LOAD FOCUS DATASET
# ------------------------------------------------

print("\n========== FOCUS CLOUD DATASET ==========\n")

if not FOCUS_FILE.exists():
    raise FileNotFoundError(
        f"FOCUS file not found: {FOCUS_FILE}"
    )

focus_df = pd.read_csv(
    FOCUS_FILE,
    low_memory=False
)

# ------------------------------------------------
# INSPECT DATASET
# ------------------------------------------------

print("Dataset Shape:")
print(focus_df.shape)

print("\nColumn Names:")
print(focus_df.columns.tolist())

print("\nFirst 5 Records:")
print(focus_df.head())

print("\nLast 5 Records:")
print(focus_df.tail())

print("\nData Types:")
print(focus_df.dtypes)

print("\nDataset Information:")
focus_df.info()

print("\nMissing Values:")
print(focus_df.isnull().sum())

print("\nDuplicate Records:")
print(focus_df.duplicated().sum())

print("\nNumerical Summary:")
print(focus_df.describe(include="all").T)

# ------------------------------------------------
# CHECK IMPORTANT FOCUS COLUMNS
# ------------------------------------------------

important_columns = [
    "ProviderName",
    "ServiceName",
    "BilledCost",
    "EffectiveCost",
    "BillingCurrency",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ConsumedQuantity",
    "ConsumedUnit"
]

print("\nImportant Column Availability:")

for column in important_columns:
    if column in focus_df.columns:
        print(f"{column}: Available")
    else:
        print(f"{column}: Not available")

print("\nFOCUS dataset inspection completed!")



# ------------------------------------------------
# LOAD UCI ONLINE RETAIL DATASET
# ------------------------------------------------

print("\n========== UCI BUSINESS DATASET ==========\n")

RETAIL_FILE = DATASET_DIR / "Online Retail.xlsx"

if not RETAIL_FILE.exists():
    raise FileNotFoundError(
        f"Retail file not found: {RETAIL_FILE}"
    )

# Check available Excel sheets
excel_file = pd.ExcelFile(RETAIL_FILE)

print("Available Excel Sheets:")
print(excel_file.sheet_names)

# Load first worksheet
retail_df = pd.read_excel(
    RETAIL_FILE,
    sheet_name=excel_file.sheet_names[0]
)

# ------------------------------------------------
# INSPECT DATASET
# ------------------------------------------------

print("\nDataset Shape:")
print(retail_df.shape)

print("\nColumn Names:")
print(retail_df.columns.tolist())

print("\nFirst 5 Records:")
print(retail_df.head())

print("\nData Types:")
print(retail_df.dtypes)

print("\nMissing Values:")
print(retail_df.isnull().sum())

print("\nDuplicate Records:")
print(retail_df.duplicated().sum())

print("\nNumerical Summary:")
print(retail_df.describe(include="all").T)

print("\nRetail dataset inspection completed!")

print("\n========== BOTH DATASETS LOADED ==========")
print("FOCUS records:", len(focus_df))
print("Retail records:", len(retail_df))
