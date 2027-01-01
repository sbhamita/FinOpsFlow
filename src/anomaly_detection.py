# ============================================================
# CLOUD COST ANOMALY DETECTION
# PHASE 6 - STEP 2: DATA PREPARATION
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE PROJECT DIRECTORIES
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "processed" / "focus_clean.csv"

REPORT_DIR = BASE_DIR / "reports" / "anomaly_detection"

VISUALIZATION_DIR = BASE_DIR / "visualizations" / "anomaly_detection"

# Create output directories if they do not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)
VISUALIZATION_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. LOAD THE CLEANED CLOUD BILLING DATASET
# ------------------------------------------------------------

df = pd.read_csv(DATASET_PATH)

print("\n========== FINOPSFLOW ANOMALY DETECTION ==========")

print("\nOriginal Dataset Shape:", df.shape)


# ------------------------------------------------------------
# 3. CREATE A RECORD IDENTIFIER
# ------------------------------------------------------------

# This helps us trace detected anomalies back to source rows.
df.insert(0, "RecordID", range(1, len(df) + 1))


# ------------------------------------------------------------
# 4. CONVERT NUMERIC COLUMNS
# ------------------------------------------------------------

numeric_columns = [
    "BilledCost",
    "EffectiveCost",
    "ConsumedQuantity"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")


# ------------------------------------------------------------
# 5. CONVERT DATE COLUMN
# ------------------------------------------------------------

df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce",
    utc=True
)


# ------------------------------------------------------------
# 6. SEPARATE POSITIVE, NEGATIVE AND ZERO COST RECORDS
# ------------------------------------------------------------

# Positive costs: used for spending anomaly detection.
positive_cost_df = df[df["BilledCost"] > 0].copy()

# Negative costs: retained for separate credit/adjustment analysis.
negative_cost_df = df[df["BilledCost"] < 0].copy()

# Zero costs: retained separately and excluded from positive spending analysis.
zero_cost_df = df[df["BilledCost"] == 0].copy()


# ------------------------------------------------------------
# 7. DISPLAY DATA PREPARATION SUMMARY
# ------------------------------------------------------------

print("\n========== DATA PREPARATION SUMMARY ==========")

print("Total Records:", len(df))

print("Positive Cost Records:", len(positive_cost_df))

print("Negative Cost Records:", len(negative_cost_df))

print("Zero Cost Records:", len(zero_cost_df))

print("\nBilling Currency Distribution:")
print(df["BillingCurrency"].value_counts(dropna=False))

print("\nProvider Distribution:")
print(df["ProviderName"].value_counts(dropna=False))

print("\nService Distribution:")
print(df["ServiceName"].value_counts(dropna=False))


# ------------------------------------------------------------
# 8. CHECK MISSING VALUES IN IMPORTANT COLUMNS
# ------------------------------------------------------------

print("\nMissing Values in Important Columns:")

important_columns = [
    "BilledCost",
    "EffectiveCost",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ProviderName",
    "ServiceName",
    "BillingCurrency"
]

print(df[important_columns].isnull().sum())


# ------------------------------------------------------------
# 9. SAVE PREPARED DATASETS
# ------------------------------------------------------------

positive_cost_df.to_csv(
    REPORT_DIR / "positive_cost_records.csv",
    index=False
)

negative_cost_df.to_csv(
    REPORT_DIR / "negative_cost_records.csv",
    index=False
)

zero_cost_df.to_csv(
    REPORT_DIR / "zero_cost_records.csv",
    index=False
)

print("\nPrepared datasets saved successfully.")

print("\n========== STEP 2 COMPLETED ==========")
