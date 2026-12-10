import pandas as pd
import numpy as np
from pathlib import Path

# Make the dataset reproducible
np.random.seed(42)

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset directories
RAW_DIR = BASE_DIR / "dataset" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# DATASET A: CLOUD BILLING DATA
# -------------------------------------------------

dates = pd.date_range(
    start="2026-07-01",
    end="2026-12-31",
    freq="D"
)

services = ["EC2", "S3", "RDS", "Lambda"]
departments = ["Development", "Production", "Marketing"]
environments = ["Development", "Testing", "Production"]

records = []

for date in dates:

    for service in services:

        for department in departments:

            usage = np.random.randint(10, 200)

            # Illustrative service costs per usage unit
            rates = {
                "EC2": 80,
                "S3": 15,
                "RDS": 100,
                "Lambda": 5
            }

            cost = usage * rates[service]

            record = {
                "billing_date": date,
                "cloud_provider": "AWS",
                "service": service,
                "department": department,
                "resource_id": f"{service}-{department[:3].upper()}",
                "region": "ap-south-1",
                "environment": np.random.choice(environments),
                "usage_quantity": usage,
                "usage_unit": "Illustrative Units",
                "cost": cost
            }

            records.append(record)

cloud_df = pd.DataFrame(records)

# Save cloud billing dataset
cloud_df.to_csv(
    RAW_DIR / "cloud_costs.csv",
    index=False
)

# -------------------------------------------------
# DATASET B: BUSINESS METRICS DATA
# -------------------------------------------------

months = pd.date_range(
    start="2026-07-01",
    end="2026-12-01",
    freq="MS"
)

business_records = []

for month in months:

    customers = np.random.randint(4000, 8000)
    orders = np.random.randint(8000, 15000)
    transactions = np.random.randint(10000, 18000)
    revenue = np.random.randint(800000, 1500000)

    business_records.append({
        "month": month.strftime("%Y-%m"),
        "total_revenue": revenue,
        "total_customers": customers,
        "total_orders": orders,
        "total_transactions": transactions
    })

business_df = pd.DataFrame(business_records)

# Save business metrics dataset
business_df.to_csv(
    RAW_DIR / "business_metrics.csv",
    index=False
)

# -------------------------------------------------
# DISPLAY RESULTS
# -------------------------------------------------

print("Dataset generation completed!")

print("\nCloud Billing Dataset:")
print(cloud_df.head())

print("\nBusiness Metrics Dataset:")
print(business_df.head())

print("\nCloud dataset shape:", cloud_df.shape)
print("Business dataset shape:", business_df.shape)

print("\nFiles saved successfully in:", RAW_DIR)
