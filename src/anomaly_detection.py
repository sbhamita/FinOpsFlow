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


# ============================================================
# PHASE 6 - STEP 3: IQR ANOMALY DETECTION
# ============================================================

print("\n========== IQR ANOMALY DETECTION ==========")

# ------------------------------------------------------------
# 1. CALCULATE QUARTILES
# ------------------------------------------------------------

Q1 = positive_cost_df["BilledCost"].quantile(0.25)

Q3 = positive_cost_df["BilledCost"].quantile(0.75)

# ------------------------------------------------------------
# 2. CALCULATE INTERQUARTILE RANGE
# ------------------------------------------------------------

IQR = Q3 - Q1

# ------------------------------------------------------------
# 3. CALCULATE UPPER ANOMALY BOUNDARY
# ------------------------------------------------------------

upper_bound = Q3 + (1.5 * IQR)

# ------------------------------------------------------------
# 4. IDENTIFY POTENTIAL HIGH-SPENDING ANOMALIES
# ------------------------------------------------------------

positive_cost_df["IQR_Upper_Anomaly"] = (
    positive_cost_df["BilledCost"] > upper_bound
)

# ------------------------------------------------------------
# 5. EXTRACT ANOMALY RECORDS
# ------------------------------------------------------------

iqr_anomalies = positive_cost_df[
    positive_cost_df["IQR_Upper_Anomaly"]
].copy()

# ------------------------------------------------------------
# 6. DISPLAY RESULTS
# ------------------------------------------------------------

print("First Quartile (Q1):", round(Q1, 6))

print("Third Quartile (Q3):", round(Q3, 6))

print("Interquartile Range (IQR):", round(IQR, 6))

print("Upper Anomaly Boundary:", round(upper_bound, 6))

print("\nTotal Positive Cost Records:", len(positive_cost_df))

print("Potential IQR Anomalies:", len(iqr_anomalies))

print("\nPotential Anomaly Records:")

if not iqr_anomalies.empty:

    display_columns = [
        "RecordID",
        "ProviderName",
        "ServiceName",
        "BilledCost",
        "EffectiveCost",
        "RegionName",
        "ResourceId",
        "IQR_Upper_Anomaly"
    ]

    print(
        iqr_anomalies[display_columns].to_string(index=False)
    )

else:

    print("No potential high-spending anomalies detected.")

# ------------------------------------------------------------
# 7. SAVE IQR RESULTS
# ------------------------------------------------------------

positive_cost_df.to_csv(
    REPORT_DIR / "positive_cost_iqr_results.csv",
    index=False
)

iqr_anomalies.to_csv(
    REPORT_DIR / "iqr_anomaly_records.csv",
    index=False
)

print("\nIQR results saved successfully.")

print("\n========== IQR DETECTION COMPLETED ==========")
