# ==================================================
#  EXPLORATORY DATA ANALYSIS
# CLOUD BILLING DATASET
# ==================================================

# Step 1: Import required libraries

import pandas as pd
import numpy as np
from pathlib import Path

# Step 2: Define project directories

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

VISUALIZATION_DIR = BASE_DIR / "visualizations"

# Step 3: Create visualization directory if it does not exist

VISUALIZATION_DIR.mkdir(parents=True, exist_ok=True)

# Step 4: Define cleaned dataset path

FOCUS_FILE = PROCESSED_DIR / "focus_clean.csv"

# Step 5: Load the cleaned FOCUS dataset

df = pd.read_csv(FOCUS_FILE)

# Step 6: Convert date columns into datetime format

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

# Step 7: Display basic dataset information

print("\n====================================")
print("FOCUS CLOUD BILLING DATA ANALYSIS")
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

# Step 8: Display basic cloud cost statistics

print("\nCloud Cost Statistics:")

print(
    df[["BilledCost", "EffectiveCost"]].describe()
)


# ==================================================
# STEP 9: TOTAL CLOUD COST ANALYSIS
# ==================================================

print("\n====================================")
print("TOTAL CLOUD COST ANALYSIS")
print("====================================")

total_billed_cost = df["BilledCost"].sum()

total_effective_cost = df["EffectiveCost"].sum()

print("\nTotal Billed Cost:", total_billed_cost)

print("Total Effective Cost:", total_effective_cost)

print("\nBilling Currency Distribution:")
print(df["BillingCurrency"].value_counts())

# ==================================================
# STEP 10: COST ANALYSIS BY CLOUD PROVIDER
# ==================================================

print("\n====================================")
print("CLOUD COST BY PROVIDER")
print("====================================")

provider_cost = (
    df.groupby(["ProviderName", "BillingCurrency"], as_index=False)
    .agg(
        TotalBilledCost=("BilledCost", "sum"),
        TotalEffectiveCost=("EffectiveCost", "sum"),
        TotalRecords=("Id", "count")
    )
    .sort_values(
        by="TotalBilledCost",
        ascending=False
    )
)

print(provider_cost.to_string(index=False))

# ==================================================
# STEP 11: COST ANALYSIS BY CLOUD SERVICE
# ==================================================

print("\n====================================")
print("CLOUD COST BY SERVICE")
print("====================================")

service_cost = (
    df.groupby(
        ["ProviderName", "ServiceName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        TotalBilledCost=("BilledCost", "sum"),
        TotalEffectiveCost=("EffectiveCost", "sum"),
        TotalRecords=("Id", "count")
    )
    .sort_values(
        by="TotalBilledCost",
        ascending=False
    )
)

print(service_cost.to_string(index=False))
