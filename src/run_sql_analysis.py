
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


# ------------------------------------------------------------
# STEP 3: EXECUTE QUERIES AND EXPORT RESULTS
# ------------------------------------------------------------

def run_analysis():

    connection = None
    cursor = None

    try:

        # Establish MySQL connection
        connection = create_connection()

        if connection is None:
            print("Database connection failed. Analysis stopped.")
            return

        # Create a cursor that returns results as dictionaries
        cursor = connection.cursor(dictionary=True)

        print("\n============================================")
        print(" FINOPSFLOW - SQL ANALYSIS RESULTS")
        print("============================================")

        # Execute each SQL query
        for query_name, sql_query in queries.items():

            print("\n--------------------------------------------")
            print(f"Running query: {query_name}")
            print("--------------------------------------------")

            cursor.execute(sql_query)

            # Fetch all rows returned by the query
            results = cursor.fetchall()

            # Convert the results into a Pandas DataFrame
            df = pd.DataFrame(results)

            # Display the query results
            if df.empty:
                print("No records found.")
            else:
                print(df.to_string(index=False))

            # Save the results as a CSV file
            output_file = REPORT_DIR / f"{query_name}.csv"

            df.to_csv(output_file, index=False)

            print(f"\nReport saved: {output_file}")

        print("\n============================================")
        print(" ALL 10 SQL QUERIES EXECUTED SUCCESSFULLY")
        print("============================================")

    except Exception as error:

        print("\nAn error occurred during SQL analysis:")
        print(error)

    finally:

        # Close cursor and database connection
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
            print("\nMySQL connection closed.")


# ------------------------------------------------------------
# STEP 4: RUN THE SCRIPT
# ------------------------------------------------------------

if __name__ == "__main__":
    run_analysis()
