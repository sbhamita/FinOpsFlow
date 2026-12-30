
# ==========================================================
# FINOPSFLOW - UNIT ECONOMICS VISUALIZATION
# ==========================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ==========================================================
# STEP 1: DEFINE PROJECT DIRECTORIES
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "unit_economics"

VISUAL_DIR = BASE_DIR / "visualizations" / "unit_economics"

VISUAL_DIR.mkdir(parents=True, exist_ok=True)

print("\n==============================================")
print(" FINOPSFLOW - UNIT ECONOMICS VISUALIZATION")
print("==============================================")

print("\nReading reports from:", REPORT_DIR)
print("Saving visualizations to:", VISUAL_DIR)


# ==========================================================
# STEP 2: DEFINE A REUSABLE BAR CHART FUNCTION
# ==========================================================

def create_bar_chart(
    df,
    category_column,
    value_column,
    title,
    x_label,
    y_label,
    filename,
    top_n=10
):

    chart_data = df.nlargest(top_n, value_column).copy()

    chart_data = chart_data.sort_values(
        by=value_column,
        ascending=True
    )

    plt.figure(figsize=(14, 8))

    plt.barh(
        chart_data[category_column].astype(str),
        chart_data[value_column]
    )

    plt.title(title, fontsize=15)
    plt.xlabel(x_label)
    plt.ylabel(y_label)

    plt.subplots_adjust(left=0.35, right=0.97, top=0.90, bottom=0.12)
    output_path = VISUAL_DIR / filename

    plt.savefig(output_path, dpi=300, bbox_inches="tight")

    plt.close()

    print("Chart saved:", output_path)


# ==========================================================
# STEP 3: CLOUD COST VISUALIZATIONS
# ==========================================================

# 3.1 Cloud provider cost contribution

provider_df = pd.read_csv(
    REPORT_DIR / "sql_cloud_provider_contribution.csv"
)

create_bar_chart(
    provider_df,
    "ProviderName",
    "Cost_Contribution_Percentage",
    "Cloud Cost Contribution by Provider",
    "Cost Contribution (%)",
    "Cloud Provider",
    "cloud_provider_contribution.png",
    top_n=10
)


# 3.2 Top 10 cloud services by billed cost

service_df = pd.read_csv(
    REPORT_DIR / "sql_cloud_service_unit_economics.csv"
)

create_bar_chart(
    service_df,
    "ServiceName",
    "Total_Billed_Cost",
    "Top 10 Cloud Services by Billed Cost",
    "Total Billed Cost (USD)",
    "Cloud Service",
    "top_10_cloud_services_unit_economics.png",
    top_n=10
)


# 3.3 Top 10 cloud resources by billed cost

resource_df = pd.read_csv(
    REPORT_DIR / "sql_cloud_top_10_resources.csv"
)

create_bar_chart(
    resource_df,
    "ResourceId",
    "Total_Billed_Cost",
    "Top 10 Cloud Resources by Billed Cost",
    "Total Billed Cost (USD)",
    "Resource ID",
    "top_10_cloud_resources.png",
    top_n=10
)


# ==========================================================
# STEP 4: RETAIL UNIT ECONOMICS VISUALIZATIONS
# ==========================================================

# 4.1 Top 10 products by revenue

product_df = pd.read_csv(
    REPORT_DIR / "sql_retail_product_unit_economics.csv"
)

create_bar_chart(
    product_df,
    "Description",
    "Total_Product_Revenue_GBP",
    "Top 10 Retail Product Entries by Revenue",
    "Revenue (GBP)",
    "Product Description",
    "top_10_retail_products.png",
    top_n=10
)


# 4.2 Top 10 customers by revenue

customer_df = pd.read_csv(
    REPORT_DIR / "sql_retail_customer_unit_economics.csv"
)

customer_df["CustomerID"] = customer_df["CustomerID"].astype(str)

create_bar_chart(
    customer_df,
    "CustomerID",
    "Total_Customer_Revenue_GBP",
    "Top 10 Customers by Revenue",
    "Revenue (GBP)",
    "Customer ID",
    "top_10_retail_customers.png",
    top_n=10
)


# 4.3 Top 10 countries by revenue

country_df = pd.read_csv(
    REPORT_DIR / "sql_retail_country_unit_economics.csv"
)

create_bar_chart(
    country_df,
    "Country",
    "Total_Revenue_GBP",
    "Top 10 Countries by Retail Revenue",
    "Revenue (GBP)",
    "Country",
    "top_10_retail_countries.png",
    top_n=10
)


# ==========================================================
# STEP 5: MONTHLY RETAIL REVENUE TREND
# ==========================================================

monthly_df = pd.read_csv(
    REPORT_DIR / "sql_retail_monthly_unit_economics.csv"
)

monthly_df["Sales_Month"] = pd.to_datetime(
    monthly_df["Sales_Month"],
    format="%Y-%m"
)

monthly_df = monthly_df.sort_values("Sales_Month")

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_df["Sales_Month"],
    monthly_df["Monthly_Revenue_GBP"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Retail Revenue Trend", fontsize=15)
plt.xlabel("Sales Month")
plt.ylabel("Monthly Revenue (GBP)")

plt.xticks(rotation=45)

plt.subplots_adjust(left=0.35, right=0.97, top=0.90, bottom=0.12)

monthly_path = VISUAL_DIR / "monthly_retail_revenue_trend.png"

plt.savefig(monthly_path, dpi=300, bbox_inches="tight")

plt.close()

print("Chart saved:", monthly_path)


# ==========================================================
# STEP 6: RETURNS AND CANCELLATIONS
# ==========================================================

returns_df = pd.read_csv(
    REPORT_DIR / "sql_retail_returns_cancellations.csv"
)

returns_row = returns_df.iloc[0]

metrics = {
    "Return Record Incidence": float(
        returns_row["Return_Record_Incidence_Percentage"]
    ),
    "Quantity Return Rate": float(
        returns_row["Quantity_Return_Rate_Percentage"]
    ),
    "Cancellation Rate": float(
        returns_row["Cancellation_Rate_Percentage"]
    )
}

plt.figure(figsize=(10, 6))

plt.bar(
    metrics.keys(),
    metrics.values()
)

plt.title("Retail Returns and Cancellation Indicators", fontsize=15)
plt.ylabel("Percentage (%)")

plt.xticks(rotation=15)

plt.subplots_adjust(left=0.35, right=0.97, top=0.90, bottom=0.12)

returns_path = VISUAL_DIR / "retail_returns_cancellations.png"

plt.savefig(returns_path, dpi=300, bbox_inches="tight")

plt.close()

print("Chart saved:", returns_path)


# ==========================================================
# STEP 7: COMPLETION SUMMARY
# ==========================================================

print("\n==============================================")
print(" UNIT ECONOMICS VISUALIZATION COMPLETED")
print("==============================================")

print("\nTotal charts generated: 8")

print("\nVisualization directory:", VISUAL_DIR)
