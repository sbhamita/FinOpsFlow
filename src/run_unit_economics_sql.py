# ==========================================================
# FINOPSFLOW - SQL UNIT ECONOMICS AUTOMATION
# ==========================================================

# Step 1: Import required libraries

import pandas as pd
from pathlib import Path

# Step 2: Import MySQL connection function

from db_connection import create_connection


# Step 3: Define project directories

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "unit_economics"

# Create report directory if it does not exist

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Step 4: Display project information

print("\n==============================================")
print(" FINOPSFLOW - SQL UNIT ECONOMICS AUTOMATION")
print("==============================================")

print("\nReport directory:", REPORT_DIR)


# ==========================================================
# STEP 5: DEFINE CLOUD UNIT ECONOMICS SQL QUERIES
# ==========================================================

queries = {

    # QUERY 1: Overall cloud unit economics

    "sql_cloud_overall_unit_economics": """
        SELECT
            BillingCurrency,
            COUNT(*) AS Total_Records,
            ROUND(SUM(BilledCost), 4) AS Total_Billed_Cost,
            ROUND(SUM(EffectiveCost), 4) AS Total_Effective_Cost,
            ROUND(AVG(BilledCost), 4) AS Average_Billed_Cost_Per_Record,
            SUM(CASE WHEN BilledCost < 0 THEN 1 ELSE 0 END)
                AS Negative_Cost_Records,
            ROUND(
                SUM(CASE WHEN BilledCost < 0 THEN 1 ELSE 0 END)
                * 100.0 / COUNT(*), 2
            ) AS Negative_Cost_Percentage
        FROM cloud_billing
        GROUP BY BillingCurrency
    """,

    # QUERY 2: Cloud provider contribution

    "sql_cloud_provider_contribution": """
        SELECT
            cb1.BillingCurrency,
            cb1.ProviderName,
            COUNT(*) AS Total_Records,
            ROUND(SUM(cb1.BilledCost), 4) AS Total_Billed_Cost,
            ROUND(SUM(cb1.EffectiveCost), 4) AS Total_Effective_Cost,
            ROUND(
                SUM(cb1.BilledCost) * 100.0 /
                NULLIF(
                    (
                        SELECT SUM(cb2.BilledCost)
                        FROM cloud_billing cb2
                        WHERE cb2.BillingCurrency = cb1.BillingCurrency
                    ), 0
                ), 4
            ) AS Cost_Contribution_Percentage
        FROM cloud_billing cb1
        GROUP BY cb1.BillingCurrency, cb1.ProviderName
        ORDER BY cb1.BillingCurrency, Total_Billed_Cost DESC
    """,

    # QUERY 3: Cloud service cost analysis

    "sql_cloud_service_unit_economics": """
        SELECT
            BillingCurrency,
            ProviderName,
            ServiceName,
            COUNT(*) AS Total_Records,
            ROUND(SUM(BilledCost), 4) AS Total_Billed_Cost,
            ROUND(SUM(EffectiveCost), 4) AS Total_Effective_Cost,
            ROUND(AVG(BilledCost), 4)
                AS Average_Billed_Cost_Per_Record
        FROM cloud_billing
        GROUP BY BillingCurrency, ProviderName, ServiceName
        ORDER BY Total_Billed_Cost DESC
        LIMIT 10
    """,

    # QUERY 4: Cost per consumed unit

    "sql_cloud_cost_per_consumed_unit": """
        SELECT
            BillingCurrency,
            ProviderName,
            ServiceName,
            ConsumedUnit,
            COUNT(*) AS Total_Records,
            ROUND(SUM(ConsumedQuantity), 4)
                AS Total_Consumed_Quantity,
            ROUND(SUM(BilledCost), 4) AS Total_Billed_Cost,
            ROUND(
                SUM(BilledCost) /
                NULLIF(SUM(ConsumedQuantity), 0), 6
            ) AS Cost_Per_Consumed_Unit
        FROM cloud_billing
        WHERE ConsumedQuantity IS NOT NULL
          AND ConsumedQuantity > 0
          AND ConsumedUnit IS NOT NULL
        GROUP BY
            BillingCurrency,
            ProviderName,
            ServiceName,
            ConsumedUnit
        ORDER BY Cost_Per_Consumed_Unit DESC
    """,

    # QUERY 5: Top 10 cloud resources

    "sql_cloud_top_10_resources": """
        SELECT
            BillingCurrency,
            ProviderName,
            ServiceName,
            ResourceId,
            COALESCE(
                NULLIF(ResourceName, ''),
                'Unknown Resource Name'
            ) AS Resource_Name,
            COUNT(*) AS Total_Records,
            ROUND(SUM(BilledCost), 4) AS Total_Billed_Cost,
            ROUND(SUM(EffectiveCost), 4) AS Total_Effective_Cost
        FROM cloud_billing
        WHERE ResourceId IS NOT NULL
          AND TRIM(ResourceId) <> ''
        GROUP BY
            BillingCurrency,
            ProviderName,
            ServiceName,
            ResourceId,
            ResourceName
        ORDER BY Total_Billed_Cost DESC
        LIMIT 10
    """,



    # ======================================================
    # QUERY 6: Overall retail unit economics
    # ======================================================

   "sql_retail_overall_unit_economics": """
        SELECT
            COUNT(*) AS Total_Sales_Records,
            ROUND(SUM(LineRevenue), 2) AS Total_Sales_Revenue_GBP,
            SUM(Quantity) AS Total_Quantity_Sold,
            COUNT(DISTINCT InvoiceNo) AS Total_Sales_Invoices,
            COUNT(DISTINCT CustomerID) AS Identified_Customers,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(COUNT(DISTINCT InvoiceNo), 0), 2
            ) AS Average_Order_Value_GBP,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(SUM(Quantity), 0), 2
            ) AS Average_Selling_Price_GBP,
            ROUND(
                SUM(
                    CASE
                        WHEN CustomerID IS NOT NULL
                        THEN LineRevenue
                        ELSE 0
                    END
                ) /
                NULLIF(COUNT(DISTINCT CustomerID), 0), 2
            ) AS Average_Revenue_Per_Customer_GBP
        FROM retail_transactions
        WHERE IsValidPositiveSale = 1
    """,

    # ======================================================
    # QUERY 7: Retail product-level unit economics
    # ======================================================

    "sql_retail_product_unit_economics": """
        SELECT
            StockCode,
            Description,
            COUNT(*) AS Total_Sales_Records,
            SUM(Quantity) AS Total_Quantity_Sold,
            COUNT(DISTINCT InvoiceNo) AS Total_Invoices,
            ROUND(SUM(LineRevenue), 2)
                AS Total_Product_Revenue_GBP,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(SUM(Quantity), 0), 2
            ) AS Average_Selling_Price_GBP
        FROM retail_transactions
        WHERE IsValidPositiveSale = 1
        GROUP BY StockCode, Description
        ORDER BY Total_Product_Revenue_GBP DESC
        LIMIT 10
    """,

    # ======================================================
    # QUERY 8: Retail customer-level unit economics
    # ======================================================

    "sql_retail_customer_unit_economics": """
        SELECT
            CustomerID,
            COUNT(*) AS Total_Sales_Records,
            COUNT(DISTINCT InvoiceNo) AS Total_Invoices,
            SUM(Quantity) AS Total_Quantity_Purchased,
            ROUND(SUM(LineRevenue), 2)
                AS Total_Customer_Revenue_GBP,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(COUNT(DISTINCT InvoiceNo), 0), 2
            ) AS Average_Order_Value_GBP
        FROM retail_transactions
        WHERE IsValidPositiveSale = 1
          AND CustomerID IS NOT NULL
          AND TRIM(CustomerID) <> ''
        GROUP BY CustomerID
        ORDER BY Total_Customer_Revenue_GBP DESC
        LIMIT 10
    """,

    # ======================================================
    # QUERY 9: Retail country-level unit economics
    # ======================================================

    "sql_retail_country_unit_economics": """
        SELECT
            Country,
            COUNT(*) AS Total_Sales_Records,
            COUNT(DISTINCT InvoiceNo) AS Total_Invoices,
            COUNT(DISTINCT CustomerID) AS Identified_Customers,
            SUM(Quantity) AS Total_Quantity_Sold,
            ROUND(SUM(LineRevenue), 2) AS Total_Revenue_GBP,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(COUNT(DISTINCT InvoiceNo), 0), 2
            ) AS Average_Order_Value_GBP
        FROM retail_transactions
        WHERE IsValidPositiveSale = 1
        GROUP BY Country
        ORDER BY Total_Revenue_GBP DESC
        LIMIT 10
    """,

    # ======================================================
    # QUERY 10: Monthly retail unit economics
    # ======================================================

    "sql_retail_monthly_unit_economics": """
        SELECT
            DATE_FORMAT(InvoiceDate, '%Y-%m') AS Sales_Month,
            COUNT(*) AS Total_Sales_Records,
            COUNT(DISTINCT InvoiceNo) AS Total_Invoices,
            SUM(Quantity) AS Total_Quantity_Sold,
            ROUND(SUM(LineRevenue), 2) AS Monthly_Revenue_GBP,
            ROUND(
                SUM(LineRevenue) /
                NULLIF(COUNT(DISTINCT InvoiceNo), 0), 2
            ) AS Average_Order_Value_GBP
        FROM retail_transactions
        WHERE IsValidPositiveSale = 1
        GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
        ORDER BY Sales_Month ASC
    """,

    # ======================================================
    # QUERY 11: Retail returns and cancellations
    # ======================================================

    "sql_retail_returns_cancellations": """
        SELECT
            (
                SELECT COUNT(*)
                FROM retail_transactions
                WHERE IsReturn = 1 AND IsCancelled = 0
            ) AS Return_Records,

            (
                SELECT ABS(COALESCE(SUM(Quantity), 0))
                FROM retail_transactions
                WHERE IsReturn = 1 AND IsCancelled = 0
            ) AS Returned_Quantity,

            (
                SELECT COUNT(*)
                FROM retail_transactions
                WHERE IsReturn = 1
                  AND IsCancelled = 0
                  AND UnitPrice <> 0
            ) AS Return_Records_With_Nonzero_UnitPrice,

            CASE
                WHEN (
                    SELECT COUNT(*)
                    FROM retail_transactions
                    WHERE IsReturn = 1
                      AND IsCancelled = 0
                      AND UnitPrice <> 0
                ) = 0
                THEN NULL
                ELSE (
                    SELECT ABS(SUM(LineRevenue))
                    FROM retail_transactions
                    WHERE IsReturn = 1 AND IsCancelled = 0
                )
            END AS Returned_Revenue_Value_GBP,

            ROUND(
                (
                    SELECT COUNT(*)
                    FROM retail_transactions
                    WHERE IsReturn = 1 AND IsCancelled = 0
                ) * 100.0 /
                NULLIF(
                    (
                        SELECT COUNT(*)
                        FROM retail_transactions
                        WHERE IsValidPositiveSale = 1
                    ), 0
                ), 2
            ) AS Return_Record_Incidence_Percentage,

            ROUND(
                (
                    SELECT ABS(SUM(Quantity))
                    FROM retail_transactions
                    WHERE IsReturn = 1 AND IsCancelled = 0
                ) * 100.0 /
                NULLIF(
                    (
                        SELECT SUM(Quantity)
                        FROM retail_transactions
                        WHERE IsValidPositiveSale = 1
                    ), 0
                ), 2
            ) AS Quantity_Return_Rate_Percentage,

            (
                SELECT COUNT(*)
                FROM retail_transactions
                WHERE IsCancelled = 1
            ) AS Cancelled_Records,

            (
                SELECT COUNT(DISTINCT InvoiceNo)
                FROM retail_transactions
                WHERE IsCancelled = 1
            ) AS Cancelled_Invoices,

            (
                SELECT COUNT(DISTINCT InvoiceNo)
                FROM retail_transactions
            ) AS Total_Distinct_Invoices,

            ROUND(
                (
                    SELECT COUNT(DISTINCT InvoiceNo)
                    FROM retail_transactions
                    WHERE IsCancelled = 1
                ) * 100.0 /
                NULLIF(
                    (
                        SELECT COUNT(DISTINCT InvoiceNo)
                        FROM retail_transactions
                    ), 0
                ), 2
            ) AS Cancellation_Rate_Percentage
    """
}


print("\nTotal SQL queries currently defined:", len(queries))


# ==========================================================
# STEP 6: CONNECT TO MYSQL AND EXECUTE SQL QUERIES
# ==========================================================

print("\nConnecting to MySQL database...")

connection = create_connection()

if connection is None:
    print("Database connection failed. Queries were not executed.")
    raise SystemExit(1)

cursor = None

try:
    cursor = connection.cursor(dictionary=True)

    # Execute all queries one by one
    for query_name, sql_query in queries.items():

        print("\n" + "=" * 60)
        print("Running query:", query_name)
        print("=" * 60)

        cursor.execute(sql_query)

        # Fetch SQL results
        rows = cursor.fetchall()

        # Convert results into a Pandas DataFrame
        df = pd.DataFrame(rows)

        # Define CSV output path
        output_file = REPORT_DIR / f"{query_name}.csv"

        # Export results to CSV
        df.to_csv(output_file, index=False)

        print("\nQuery Results:")
        print(df.to_string(index=False))

        print("\nReport saved:", output_file)

    print("\nAll SQL unit economics queries executed successfully!")

except Exception as e:
    print("\nSQL execution failed:", e)
    raise

finally:
    if cursor is not None:
        cursor.close()

    connection.close()

    print("\nMySQL connection closed.")
