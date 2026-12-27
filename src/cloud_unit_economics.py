# ==========================================================
# CLOUD UNIT ECONOMICS ANALYSIS
# ==========================================================

# Step 1: Import required libraries

import pandas as pd
import json
from pathlib import Path


# Step 2: Define project directories

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

REPORT_DIR = BASE_DIR / "reports" / "unit_economics"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Step 3: Load cleaned cloud billing dataset

FOCUS_FILE = PROCESSED_DIR / "focus_clean.csv"

if not FOCUS_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {FOCUS_FILE}")

df = pd.read_csv(FOCUS_FILE, low_memory=False)

print("\n==========================================")
print(" FINOPSFLOW - CLOUD UNIT ECONOMICS")
print("==========================================")

print("\nDataset Shape:", df.shape)


# Step 4: Validate required columns

required_columns = [
    "ProviderName",
    "ServiceName",
    "BilledCost",
    "EffectiveCost",
    "BillingCurrency",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ResourceId",
    "ResourceName"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing: {missing_columns}"
    )


# Step 5: Convert numeric columns

df["BilledCost"] = pd.to_numeric(
    df["BilledCost"], errors="coerce"
)

df["EffectiveCost"] = pd.to_numeric(
    df["EffectiveCost"], errors="coerce"
)

df["ConsumedQuantity"] = pd.to_numeric(
    df["ConsumedQuantity"], errors="coerce"
)


# Step 6: Calculate overall cloud cost metrics
# Keep currencies separate.

overall_summary = (
    df.groupby("BillingCurrency", dropna=False)
    .agg(
        Total_Records=("BilledCost", "size"),
        Total_Billed_Cost=("BilledCost", "sum"),
        Total_Effective_Cost=("EffectiveCost", "sum"),
        Negative_Cost_Records=(
            "BilledCost",
            lambda values: (values < 0).sum()
        )
    )
    .reset_index()
)

overall_summary["Average_Billed_Cost_Per_Record"] = (
    overall_summary["Total_Billed_Cost"]
    / overall_summary["Total_Records"]
)

overall_summary["Negative_Cost_Percentage"] = (
    overall_summary["Negative_Cost_Records"]
    / overall_summary["Total_Records"]
    * 100
)

print("\n--- OVERALL CLOUD COST SUMMARY ---")
print(overall_summary.round(4))


# Step 7: Calculate provider cost contribution

provider_summary = (
    df.groupby(
        ["BillingCurrency", "ProviderName"],
        dropna=False
    )
    .agg(
        Total_Records=("BilledCost", "size"),
        Total_Billed_Cost=("BilledCost", "sum"),
        Total_Effective_Cost=("EffectiveCost", "sum")
    )
    .reset_index()
)

currency_totals = overall_summary[
    ["BillingCurrency", "Total_Billed_Cost"]
].rename(
    columns={
        "Total_Billed_Cost": "Currency_Total_Billed_Cost"
    }
)

provider_summary = provider_summary.merge(
    currency_totals,
    on="BillingCurrency",
    how="left"
)

provider_summary["Cost_Contribution_Percentage"] = (
    provider_summary["Total_Billed_Cost"]
    / provider_summary["Currency_Total_Billed_Cost"]
    * 100
)

print("\n--- PROVIDER COST CONTRIBUTION ---")
print(provider_summary.round(4))


# Step 8: Calculate cloud cost by service

service_summary = (
    df.groupby(
        ["BillingCurrency", "ProviderName", "ServiceName"],
        dropna=False
    )
    .agg(
        Total_Records=("BilledCost", "size"),
        Total_Billed_Cost=("BilledCost", "sum"),
        Total_Effective_Cost=("EffectiveCost", "sum")
    )
    .reset_index()
    .sort_values(
        by="Total_Billed_Cost",
        ascending=False
    )
)

print("\n--- TOP 10 CLOUD SERVICES BY BILLED COST ---")
print(service_summary.head(10).round(4))


# Step 9: Calculate cost per consumed unit
# Only positive, non-null consumed quantities are used.
# Different consumption units are kept separate.

unit_df = df[
    df["ConsumedQuantity"].notna()
    & (df["ConsumedQuantity"] > 0)
].copy()

unit_cost_summary = (
    unit_df.groupby(
        [
            "BillingCurrency",
            "ProviderName",
            "ServiceName",
            "ConsumedUnit"
        ],
        dropna=False
    )
    .agg(
        Total_Consumed_Quantity=("ConsumedQuantity", "sum"),
        Total_Billed_Cost=("BilledCost", "sum"),
        Total_Records=("ConsumedQuantity", "size")
    )
    .reset_index()
)

unit_cost_summary["Cost_Per_Consumed_Unit"] = (
    unit_cost_summary["Total_Billed_Cost"]
    / unit_cost_summary["Total_Consumed_Quantity"]
)

print("\n--- COST PER CONSUMED UNIT ---")
print(unit_cost_summary.head(20).round(6))



# Step 10: Calculate aggregated resource-level costs

resource_df = df[
    df["ResourceId"].notna()
].copy()

# Replace missing resource names with a readable label

resource_df["ResourceName"] = (
    resource_df["ResourceName"].fillna("Unknown Resource Name")
)

resource_summary = (
    resource_df.groupby(
        [
            "BillingCurrency",
            "ProviderName",
            "ServiceName",
            "ResourceId",
            "ResourceName"
        ],
        dropna=False
    )
    .agg(
        Total_Billed_Cost=("BilledCost", "sum"),
        Total_Effective_Cost=("EffectiveCost", "sum"),
        Total_Records=("BilledCost", "size")
    )
    .reset_index()
    .sort_values(
        by="Total_Billed_Cost",
        ascending=False
    )
)

print("\n--- TOP 10 AGGREGATED RESOURCES BY BILLED COST ---")

print(
    resource_summary.head(10).round(4).to_string(index=False)
)


# Step 11: Export reports to CSV

reports = {
    "cloud_overall_unit_economics.csv": overall_summary,
    "cloud_provider_contribution.csv": provider_summary,
    "cloud_service_unit_economics.csv": service_summary,
    "cloud_cost_per_consumed_unit.csv": unit_cost_summary,
    "cloud_top_10_resources.csv": resource_summary
}

for filename, report_df in reports.items():

    output_path = REPORT_DIR / filename

    report_df.to_csv(output_path, index=False)

    print(f"Report saved: {output_path}")


# Step 12: Complete the analysis

print("\n==========================================")
print(" CLOUD UNIT ECONOMICS ANALYSIS COMPLETED")
print("==========================================")

print("\nTotal reports generated:", len(reports))
print("Report directory:", REPORT_DIR)
