# ==================================================
# LOAD CLEANED DATASETS INTO MYSQL
# ==================================================

import pandas as pd
import numpy as np
import mysql.connector
from mysql.connector import Error
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

FOCUS_FILE = PROCESSED_DIR / "focus_clean.csv"
RETAIL_FILE = PROCESSED_DIR / "retail_clean.csv"

# --------------------------------------------------
# 2. MYSQL CONFIGURATION
# --------------------------------------------------

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "finopsflow",
    "port": 3306
}

BATCH_SIZE = 1000

# --------------------------------------------------
# 3. DATABASE TABLE COLUMNS
# --------------------------------------------------

FOCUS_COLUMNS = [
    "AvailabilityZone", "BilledCost", "BillingAccountId",
    "BillingAccountName", "BillingCurrency", "BillingPeriodEnd",
    "BillingPeriodStart", "ChargeCategory", "ChargeDescription",
    "ChargeFrequency", "ChargePeriodEnd", "ChargePeriodStart",
    "CommitmentDiscountCategory", "CommitmentDiscountId",
    "CommitmentDiscountStatus", "CommitmentDiscountType",
    "ConsumedQuantity", "ConsumedUnit", "ContractedCost",
    "ContractedUnitPrice", "EffectiveCost", "InvoiceIssuerName",
    "ListCost", "ListUnitPrice", "PricingCategory",
    "PricingQuantity", "PricingUnit", "ProviderName",
    "PublisherName", "RegionId", "RegionName", "ResourceId",
    "ResourceName", "ResourceType", "ServiceCategory", "Id",
    "ServiceName", "SkuId", "SkuPriceId", "SubAccountId",
    "SubAccountName", "Tags", "HasNegativeCost"
]

RETAIL_COLUMNS = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
    "IsCancelled", "IsReturn", "LineRevenue", "NeedsReview",
    "IsValidPositiveSale"
]

# --------------------------------------------------
# 4. PREPARE DATA FOR MYSQL
# --------------------------------------------------

def prepare_dataframe(df, date_columns, boolean_columns):

    # Convert date columns into UTC datetime values.
    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        ).dt.tz_convert(None)

    # Convert boolean columns into MySQL-compatible values.
    for column in boolean_columns:
        df[column] = df[column].map(
            lambda value: None if pd.isna(value) else bool(value)
        )

    # Replace Pandas missing values with Python None.
    df = df.astype(object).where(pd.notna(df), None)

    # Convert Pandas/NumPy values into native Python values.
    for column in df.columns:
        df[column] = df[column].map(
            lambda value: (
                value.to_pydatetime()
                if isinstance(value, pd.Timestamp)
                else value.item()
                if isinstance(value, np.generic)
                else value
            )
        )

    return df


# --------------------------------------------------
# 5. INSERT DATA IN BATCHES
# --------------------------------------------------

def insert_dataframe(connection, df, table_name, columns):

    cursor = connection.cursor()

    column_names = ", ".join(f"`{column}`" for column in columns)

    placeholders = ", ".join(["%s"] * len(columns))

    query = f"""
        INSERT INTO `{table_name}` ({column_names})
        VALUES ({placeholders})
    """

    total_rows = len(df)

    try:
        for start in range(0, total_rows, BATCH_SIZE):

            batch = df.iloc[start:start + BATCH_SIZE]

            records = list(
                batch[columns].itertuples(
                    index=False,
                    name=None
                )
            )

            cursor.executemany(query, records)

            connection.commit()

            print(
                f"{table_name}: "
                f"{min(start + BATCH_SIZE, total_rows)} "
                f"/ {total_rows} rows inserted"
            )

        print(f"\nCompleted loading {table_name}.")

    except Error:
        connection.rollback()
        raise

    finally:
        cursor.close()


# --------------------------------------------------
# 6. MAIN FUNCTION
# --------------------------------------------------

def main():

    connection = None

    try:

        # Check whether both cleaned files exist.
        if not FOCUS_FILE.exists():
            raise FileNotFoundError(
                f"FOCUS file not found: {FOCUS_FILE}"
            )

        if not RETAIL_FILE.exists():
            raise FileNotFoundError(
                f"Retail file not found: {RETAIL_FILE}"
            )

        print("Loading cleaned datasets...")

        # Read cleaned CSV files.
        focus_df = pd.read_csv(FOCUS_FILE, low_memory=False)
        retail_df = pd.read_csv(RETAIL_FILE, low_memory=False)

        # Validate expected columns before inserting.
        for column in FOCUS_COLUMNS:
            if column not in focus_df.columns:
                raise ValueError(
                    f"Missing FOCUS column: {column}"
                )

        for column in RETAIL_COLUMNS:
            if column not in retail_df.columns:
                raise ValueError(
                    f"Missing Retail column: {column}"
                )

        print("FOCUS rows:", len(focus_df))
        print("Retail rows:", len(retail_df))

        # Prepare dates and boolean fields.
        focus_df = prepare_dataframe(
            focus_df,
            [
                "BillingPeriodEnd", "BillingPeriodStart",
                "ChargePeriodEnd", "ChargePeriodStart"
            ],
            ["HasNegativeCost"]
        )

        retail_df = prepare_dataframe(
            retail_df,
            ["InvoiceDate"],
            [
                "IsCancelled", "IsReturn",
                "NeedsReview", "IsValidPositiveSale"
            ]
        )

        # Connect to MySQL.
        connection = mysql.connector.connect(**DB_CONFIG)

        if not connection.is_connected():
            raise ConnectionError("MySQL connection failed.")

        print("\nConnected to MySQL successfully.")

        # Avoid accidentally inserting duplicate records.
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM cloud_billing")
        cloud_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM retail_transactions")
        retail_count = cursor.fetchone()[0]

        cursor.close()

        if cloud_count > 0 or retail_count > 0:
            raise RuntimeError(
                "One or both target tables already contain data. "
                "No rows were inserted. Check the tables before "
                "deciding whether to reload them."
            )

        # Insert FOCUS data.
        insert_dataframe(
            connection,
            focus_df,
            "cloud_billing",
            FOCUS_COLUMNS
        )

        # Insert Retail data.
        insert_dataframe(
            connection,
            retail_df,
            "retail_transactions",
            RETAIL_COLUMNS
        )

        print("\nAll datasets loaded successfully!")

    except (Error, ValueError, RuntimeError, FileNotFoundError,
            ConnectionError) as e:

        print("\nData loading failed:", e)

    finally:

        if connection is not None and connection.is_connected():
            connection.close()
            print("MySQL connection closed.")


if __name__ == "__main__":
    main()
