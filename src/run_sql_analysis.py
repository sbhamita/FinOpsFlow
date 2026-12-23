
# ============================================================
# FINOPSFLOW - RUN SQL ANALYSIS USING PYTHON
# ============================================================

import pandas as pd
from pathlib import Path

# Import the existing MySQL connection function
from db_connection import create_connection


# ------------------------------------------------------------
# STEP 1: DEFINE PROJECT DIRECTORIES
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "sql_analysis"

# Create the output directory if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# STEP 2: DEFINE THE 10 SQL ANALYSIS QUERIES
# ------------------------------------------------------------

queries = {

    # QUERY 1: Total cloud cost by provider
    "cloud_cost_by_provider": """
        SELECT
            ProviderName,
            COUNT(*) AS total_records,
            ROUND(SUM(BilledCost), 4) AS total_billed_cost,
            ROUND(SUM(EffectiveCost), 4) AS total_effective_cost
        FROM cloud_billing
        GROUP BY ProviderName
        ORDER BY total_billed_cost DESC;
    """,

    # QUERY 2: Cloud cost by service
    "cloud_cost_by_service": """
        SELECT
            ServiceName,
            COUNT(*) AS total_records,
            ROUND(SUM(BilledCost), 4) AS total_billed_cost
        FROM cloud_billing
        GROUP BY ServiceName
        ORDER BY total_billed_cost DESC
        LIMIT 10;
    """,

    # QUERY 3: Cloud cost by region
    "cloud_cost_by_region": """
        SELECT
            RegionName,
            ROUND(SUM(BilledCost), 4) AS total_billed_cost
        FROM cloud_billing
        GROUP BY RegionName
        ORDER BY total_billed_cost DESC;
    """,

    # QUERY 4: Daily cloud cost trend
    "daily_cloud_cost": """
        SELECT
            DATE(ChargePeriodStart) AS billing_date,
            ROUND(SUM(BilledCost), 4) AS daily_billed_cost
        FROM cloud_billing
        WHERE ChargePeriodStart IS NOT NULL
        GROUP BY DATE(ChargePeriodStart)
        ORDER BY billing_date;
    """,

    # QUERY 5: Negative cloud cost investigation
    "negative_cloud_costs": """
        SELECT
            ProviderName,
            ServiceName,
            COUNT(*) AS negative_cost_records,
            ROUND(SUM(BilledCost), 4) AS total_negative_cost
        FROM cloud_billing
        WHERE BilledCost < 0
        GROUP BY ProviderName, ServiceName
        ORDER BY total_negative_cost ASC;
    """,

    # QUERY 6: Monthly retail revenue
    "monthly_retail_revenue": """
        SELECT
            DATE_FORMAT(InvoiceDate, '%Y-%m') AS sales_month,
            COUNT(*) AS total_sales_records,
            ROUND(SUM(LineRevenue), 2) AS monthly_revenue
        FROM retail_transactions
        WHERE IsValidPositiveSale = TRUE
        GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
        ORDER BY sales_month;
    """,

    # QUERY 7: Top 10 products by revenue
    "top_10_products": """
        SELECT
            StockCode,
            MAX(Description) AS product_name,
            SUM(Quantity) AS total_quantity_sold,
            ROUND(SUM(LineRevenue), 2) AS total_revenue
        FROM retail_transactions
        WHERE IsValidPositiveSale = TRUE
        GROUP BY StockCode
        ORDER BY total_revenue DESC
        LIMIT 10;
    """,

    # QUERY 8: Revenue by country
    "revenue_by_country": """
        SELECT
            Country,
            COUNT(*) AS total_transactions,
            ROUND(SUM(LineRevenue), 2) AS total_revenue
        FROM retail_transactions
        WHERE IsValidPositiveSale = TRUE
        GROUP BY Country
        ORDER BY total_revenue DESC
        LIMIT 10;
    """,

    # QUERY 9: Top 10 customers by revenue
    "top_10_customers": """
        SELECT
            CustomerID,
            COUNT(DISTINCT InvoiceNo) AS total_invoices,
            ROUND(SUM(LineRevenue), 2) AS total_revenue
        FROM retail_transactions
        WHERE IsValidPositiveSale = TRUE
          AND CustomerID IS NOT NULL
        GROUP BY CustomerID
        ORDER BY total_revenue DESC
        LIMIT 10;
    """,

    # QUERY 10: Returns and cancellations summary
    "returns_cancellations_summary": """
        SELECT
            SUM(CASE
                WHEN IsCancelled = TRUE THEN 1
                ELSE 0
            END) AS cancelled_records,

            SUM(CASE
                WHEN IsReturn = TRUE AND IsCancelled = FALSE THEN 1
                ELSE 0
            END) AS return_records,

            SUM(CASE
                WHEN IsValidPositiveSale = TRUE THEN 1
                ELSE 0
            END) AS valid_sale_records

        FROM retail_transactions;
    """
}


