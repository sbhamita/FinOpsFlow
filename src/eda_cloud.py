# ==================================================
#  EXPLORATORY DATA ANALYSIS
# CLOUD BILLING DATASET
# ==================================================

# Step 1: Import required libraries

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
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



# ==================================================
# STEP 12: CLOUD PROVIDER COST VISUALIZATION
# ==================================================

print("\nGenerating cloud provider cost chart...")

plt.figure(figsize=(9, 5))

plt.bar(
    provider_cost["ProviderName"],
    provider_cost["TotalBilledCost"]
)

plt.title("Cloud Cost by Provider")
plt.xlabel("Cloud Provider")
plt.ylabel("Total Billed Cost (USD)")

plt.xticks(rotation=15)

plt.tight_layout()

provider_chart = VISUALIZATION_DIR / "cloud_cost_by_provider.png"

plt.savefig(provider_chart, dpi=300, bbox_inches="tight")

plt.show()

plt.close()

print("Provider chart saved:", provider_chart)


# ==================================================
# STEP 13: TOP 10 CLOUD SERVICES COST VISUALIZATION
# ==================================================

print("\nGenerating top 10 cloud services chart...")

top_services = service_cost.head(10).copy()

plt.figure(figsize=(12, 7))

bars = plt.barh(
    top_services["ServiceName"],
    top_services["TotalBilledCost"]
)

plt.title("Top 10 Cloud Services by Billed Cost")
plt.xlabel("Total Billed Cost (USD)")
plt.ylabel("Cloud Service")

# Display cost values beside each bar
for bar in bars:

    width = bar.get_width()

    plt.text(
        width,
        bar.get_y() + bar.get_height() / 2,
        f" ${width:.4f}",
        va="center"
    )

plt.gca().invert_yaxis()

plt.tight_layout()

service_chart = VISUALIZATION_DIR / "top_10_cloud_services.png"

plt.savefig(service_chart, dpi=300, bbox_inches="tight")

plt.show()

plt.close()

print("Service chart saved:", service_chart)



# ==================================================
# STEP 14: REGIONAL CLOUD COST ANALYSIS
# ==================================================

print("\n====================================")
print("CLOUD COST BY REGION")
print("====================================")

# Count records with missing region information

missing_region_count = df["RegionName"].isna().sum()

print("\nRecords with missing region:", missing_region_count)

# Create a separate dataset containing known regions

region_df = df.dropna(subset=["RegionName"]).copy()

# Group cloud costs by provider and region

region_cost = (
    region_df.groupby(
        ["ProviderName", "RegionName", "BillingCurrency"],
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

print("\nRegional Cost Summary:")

print(region_cost.to_string(index=False))


# ==================================================
# STEP 15: REGIONAL COST VISUALIZATION
# ==================================================

print("\nGenerating regional cost chart...")

# Select the top 10 provider-region combinations

top_regions = region_cost.head(10).copy()

# Create readable labels

top_regions["RegionLabel"] = (
    top_regions["ProviderName"] + " - " +
    top_regions["RegionName"]
)

plt.figure(figsize=(12, 7))

bars = plt.barh(
    top_regions["RegionLabel"],
    top_regions["TotalBilledCost"]
)

plt.title("Top 10 Cloud Provider Regions by Billed Cost")
plt.xlabel("Total Billed Cost (USD)")
plt.ylabel("Cloud Provider and Region")

# Display cost values beside the bars

for bar in bars:

    width = bar.get_width()

    plt.text(
        width,
        bar.get_y() + bar.get_height() / 2,
        f" ${width:.4f}",
        va="center"
    )

plt.gca().invert_yaxis()

plt.tight_layout()

region_chart = VISUALIZATION_DIR / "cloud_cost_by_region.png"

plt.savefig(region_chart, dpi=300, bbox_inches="tight")

plt.show()

plt.close()

print("Regional cost chart saved:", region_chart)


# ==================================================
# STEP 16: BILLING PERIOD TREND ANALYSIS
# ==================================================

print("\n====================================")
print("BILLING PERIOD TREND ANALYSIS")
print("====================================")

# Check missing charge period dates

missing_charge_dates = df["ChargePeriodStart"].isna().sum()

print("\nMissing Charge Period Start Dates:", missing_charge_dates)

# Create a separate DataFrame with valid charge dates

trend_df = df.dropna(
    subset=["ChargePeriodStart"]
).copy()

# Extract the date from the timestamp

trend_df["ChargeDate"] = (
    trend_df["ChargePeriodStart"].dt.date
)

# Group costs by charge date and currency

daily_cost = (
    trend_df.groupby(
        ["ChargeDate", "BillingCurrency"],
        as_index=False
    )
    .agg(
        TotalBilledCost=("BilledCost", "sum"),
        TotalEffectiveCost=("EffectiveCost", "sum"),
        TotalRecords=("Id", "count")
    )
    .sort_values("ChargeDate")
)

print("\nDaily Cloud Cost Summary:")

print(daily_cost.to_string(index=False))

# Display the date range

print("\nCharge Date Range:")
print("Start Date:", trend_df["ChargeDate"].min())
print("End Date:", trend_df["ChargeDate"].max())

# ==================================================
# STEP 17: DAILY CLOUD COST VISUALIZATION
# ==================================================

print("\nGenerating daily cloud cost charts...")

# Create a separate chart for each billing currency

for currency in daily_cost["BillingCurrency"].unique():

    currency_data = daily_cost[
        daily_cost["BillingCurrency"] == currency
    ].copy()

    plt.figure(figsize=(12, 6))

    plt.plot(
        currency_data["ChargeDate"],
        currency_data["TotalBilledCost"],
        marker="o",
        label="Billed Cost"
    )

    plt.plot(
        currency_data["ChargeDate"],
        currency_data["TotalEffectiveCost"],
        marker="o",
        label="Effective Cost"
    )

    plt.title(
        f"Daily Cloud Cost Trend ({currency})"
    )

    plt.xlabel("Charge Date")
    plt.ylabel(f"Cost ({currency})")

    plt.xticks(rotation=45)

    plt.legend()

    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    currency_name = str(currency).lower().replace(" ", "_")

    trend_chart = (
        VISUALIZATION_DIR /
        f"daily_cloud_cost_trend_{currency_name}.png"
    )

    plt.savefig(
        trend_chart,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    plt.close()

    print("Daily trend chart saved:", trend_chart)


# ==================================================
# STEP 18: NEGATIVE COST INVESTIGATION
# ==================================================

print("\n====================================")
print("NEGATIVE CLOUD COST INVESTIGATION")
print("====================================")

# Identify records with negative billed or effective costs

negative_cost_df = df[
    (df["BilledCost"] < 0) |
    (df["EffectiveCost"] < 0)
].copy()

# Count negative billed and effective cost records separately

negative_billed_count = (
    df["BilledCost"] < 0
).sum()

negative_effective_count = (
    df["EffectiveCost"] < 0
).sum()

total_negative_records = len(negative_cost_df)

print("\nTotal records with negative billed cost:",
      negative_billed_count)

print("Total records with negative effective cost:",
      negative_effective_count)

print("Total unique records with either negative cost:",
      total_negative_records)

# Calculate total negative billed and effective amounts

total_negative_billed = df.loc[
    df["BilledCost"] < 0,
    "BilledCost"
].sum()

total_negative_effective = df.loc[
    df["EffectiveCost"] < 0,
    "EffectiveCost"
].sum()

print("\nTotal Negative Billed Cost:",
      total_negative_billed)

print("Total Negative Effective Cost:",
      total_negative_effective)

# ==================================================
# STEP 19: NEGATIVE COST ANALYSIS BY PROVIDER
# ==================================================

print("\n====================================")
print("NEGATIVE COST BY PROVIDER")
print("====================================")

negative_provider_summary = (
    negative_cost_df.groupby(
        ["ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        NegativeBilledRecords=(
            "BilledCost",
            lambda values: (values < 0).sum()
        ),
        NegativeEffectiveRecords=(
            "EffectiveCost",
            lambda values: (values < 0).sum()
        ),
        TotalNegativeBilledCost=(
            "BilledCost",
            lambda values: values[values < 0].sum()
        ),
        TotalNegativeEffectiveCost=(
            "EffectiveCost",
            lambda values: values[values < 0].sum()
        ),
        TotalAffectedRecords=("Id", "count")
    )
    .sort_values(
        by="TotalNegativeBilledCost",
        ascending=True
    )
)

print("\nNegative Cost Summary by Provider:")

print(negative_provider_summary.to_string(index=False))

# ==================================================
# STEP 20: NEGATIVE COST ANALYSIS BY SERVICE
# ==================================================

print("\n====================================")
print("NEGATIVE COST BY SERVICE")
print("====================================")

negative_service_summary = (
    negative_cost_df.groupby(
        ["ProviderName", "ServiceName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        NegativeBilledRecords=(
            "BilledCost",
            lambda values: (values < 0).sum()
        ),
        NegativeEffectiveRecords=(
            "EffectiveCost",
            lambda values: (values < 0).sum()
        ),
        TotalNegativeBilledCost=(
            "BilledCost",
            lambda values: values[values < 0].sum()
        ),
        TotalNegativeEffectiveCost=(
            "EffectiveCost",
            lambda values: values[values < 0].sum()
        ),
        TotalAffectedRecords=("Id", "count")
    )
    .sort_values(
        by="TotalNegativeBilledCost",
        ascending=True
    )
)

print("\nNegative Cost Summary by Service:")

print(negative_service_summary.to_string(index=False))

# ==================================================
# STEP 21: DISPLAY NEGATIVE COST RECORD DETAILS
# ==================================================

print("\n====================================")
print("NEGATIVE COST RECORD DETAILS")
print("====================================")

negative_columns = [
    "Id",
    "ProviderName",
    "ServiceName",
    "RegionName",
    "ChargePeriodStart",
    "BilledCost",
    "EffectiveCost",
    "BillingCurrency",
    "HasNegativeCost"
]

print(
    negative_cost_df[negative_columns]
    .sort_values(by="ChargePeriodStart")
    .to_string(index=False)
)


# ==================================================
# STEP 22: NEGATIVE COST VISUALIZATION
# ==================================================

print("\nGenerating negative cost chart...")

# Keep only services with negative billed cost totals

negative_services = negative_service_summary[
    negative_service_summary["TotalNegativeBilledCost"] < 0
].copy()

if not negative_services.empty:

    negative_services["ServiceLabel"] = (
        negative_services["ProviderName"] + " - " +
        negative_services["ServiceName"]
    )

    plt.figure(figsize=(12, 7))

    bars = plt.barh(
        negative_services["ServiceLabel"],
        negative_services["TotalNegativeBilledCost"]
    )

    plt.title("Negative Billed Cost by Cloud Service")
    plt.xlabel("Negative Billed Cost (USD)")
    plt.ylabel("Cloud Provider and Service")

    for bar in bars:

        width = bar.get_width()

        plt.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f" ${width:.4f}",
            va="center",
            ha="right"
        )

    plt.gca().invert_yaxis()
      # Add extra space on the left for negative value labels

    ax = plt.gca()

    ax.set_xlim(
        negative_services["TotalNegativeBilledCost"].min() * 1.25,
        0.05
    )

    plt.tight_layout()

    negative_chart = (
        VISUALIZATION_DIR / "negative_cloud_cost_by_service.png"
    )

    plt.savefig(
        negative_chart,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    plt.close()

    print("Negative cost chart saved:", negative_chart)

else:

    print("No negative billed cost services found.")

# ==================================================
# STEP 23: SAVE NEGATIVE COST REPORTS
# ==================================================

print("\nSaving negative cost reports...")

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Save individual negative cost records

negative_records_file = (
    REPORT_DIR / "negative_cost_records.csv"
)

negative_cost_df.to_csv(
    negative_records_file,
    index=False
)

# Save negative cost summary by service

negative_summary_file = (
    REPORT_DIR / "negative_cost_summary.csv"
)

negative_service_summary.to_csv(
    negative_summary_file,
    index=False
)

print("Negative cost records saved:", negative_records_file)

print("Negative cost summary saved:", negative_summary_file)



# ==================================================
# STEP 24: CONSOLIDATED CLOUD EDA REPORT
# ==================================================

print("\n====================================")
print("GENERATING CLOUD EDA REPORT")
print("====================================")

# Create reports directory

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Identify highest-cost provider

top_provider = provider_cost.iloc[0]

# Identify highest-cost service

top_service = service_cost.iloc[0]

# Identify highest-cost provider-region combination

top_region = region_cost.iloc[0]

# Identify highest daily billed cost

highest_daily_cost = daily_cost.loc[
    daily_cost["TotalBilledCost"].idxmax()
]

# Identify lowest daily billed cost

lowest_daily_cost = daily_cost.loc[
    daily_cost["TotalBilledCost"].idxmin()
]

# Build consolidated report

cloud_eda_report = {

    "dataset_information": {
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "billing_currency": df["BillingCurrency"].unique().tolist(),
        "billing_period_start": str(
            df["BillingPeriodStart"].min()
        ),
        "billing_period_end": str(
            df["BillingPeriodEnd"].max()
        )
    },

    "overall_cost_analysis": {
        "total_billed_cost": float(total_billed_cost),
        "total_effective_cost": float(total_effective_cost)
    },

    "provider_analysis": {
        "highest_cost_provider": str(
            top_provider["ProviderName"]
        ),
        "highest_provider_billed_cost": float(
            top_provider["TotalBilledCost"]
        )
    },

    "service_analysis": {
        "highest_cost_service": str(
            top_service["ServiceName"]
        ),
        "highest_service_billed_cost": float(
            top_service["TotalBilledCost"]
        )
    },

    "regional_analysis": {
        "highest_cost_region": str(
            top_region["RegionName"]
        ),
        "highest_region_provider": str(
            top_region["ProviderName"]
        ),
        "highest_region_billed_cost": float(
            top_region["TotalBilledCost"]
        ),
        "missing_region_records": int(
            missing_region_count
        )
    },

    "daily_cost_analysis": {
        "start_date": str(
            daily_cost["ChargeDate"].min()
        ),
        "end_date": str(
            daily_cost["ChargeDate"].max()
        ),
        "highest_daily_billed_cost": float(
            highest_daily_cost["TotalBilledCost"]
        ),
        "highest_cost_date": str(
            highest_daily_cost["ChargeDate"]
        ),
        "lowest_daily_billed_cost": float(
            lowest_daily_cost["TotalBilledCost"]
        ),
        "lowest_cost_date": str(
            lowest_daily_cost["ChargeDate"]
        )
    },

    "negative_cost_analysis": {
        "negative_billed_records": int(
            negative_billed_count
        ),
        "negative_effective_records": int(
            negative_effective_count
        ),
        "unique_negative_records": int(
            total_negative_records
        ),
        "total_negative_billed_cost": float(
            total_negative_billed
        ),
        "total_negative_effective_cost": float(
            total_negative_effective
        )
    }
}

# Save report as JSON

eda_report_file = REPORT_DIR / "cloud_eda_report.json"

with open(
    eda_report_file,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        cloud_eda_report,
        file,
        indent=4
    )

print("\nCloud EDA report saved:", eda_report_file)


# ==================================================
# STEP 25: EXPORT EDA SUMMARY TABLES
# ==================================================

print("\nExporting EDA summary tables...")

provider_cost.to_csv(
    REPORT_DIR / "provider_cost_summary.csv",
    index=False
)

service_cost.to_csv(
    REPORT_DIR / "service_cost_summary.csv",
    index=False
)

region_cost.to_csv(
    REPORT_DIR / "region_cost_summary.csv",
    index=False
)

daily_cost.to_csv(
    REPORT_DIR / "daily_cost_summary.csv",
    index=False
)

print("Provider summary exported.")
print("Service summary exported.")
print("Region summary exported.")
print("Daily cost summary exported.")


# ==================================================
# STEP 26: CLOUD EDA COMPLETION
# ==================================================

print("\n====================================")
print("CLOUD EDA IMPLEMENTATION COMPLETED")
print("====================================")

print("\nTotal Billed Cost:", total_billed_cost)

print("Highest Cost Provider:",
      top_provider["ProviderName"])

print("Highest Cost Service:",
      top_service["ServiceName"])

print("Highest Cost Region:",
      top_region["RegionName"])

print("Negative Cost Records:",
      total_negative_records)

print("\nAll Cloud EDA reports and summaries saved successfully!")
