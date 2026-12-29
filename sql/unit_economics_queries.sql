
-- =====================================================
-- FINOPSFLOW
-- PHASE 5: UNIT ECONOMICS ANALYSIS
-- =====================================================

-- Database: finopsflow
-- Cloud Table: cloud_billing
-- Retail Table: retail_transactions

-- Cloud Currency: USD
-- Retail Currency: GBP

-- Purpose:
-- Calculate cloud cost efficiency and retail
-- business performance using MySQL.

-- IMPORTANT:
-- Cloud and retail datasets are independent.
-- Do not combine their financial metrics.



-- =====================================================
-- QUERY 1: OVERALL CLOUD UNIT ECONOMICS
-- =====================================================

SELECT
    BillingCurrency,

    COUNT(*) AS Total_Records,

    ROUND(SUM(BilledCost), 4)
        AS Total_Billed_Cost,

    ROUND(SUM(EffectiveCost), 4)
        AS Total_Effective_Cost,

    ROUND(AVG(BilledCost), 4)
        AS Average_Billed_Cost_Per_Record,

    SUM(
        CASE
            WHEN BilledCost < 0 THEN 1
            ELSE 0
        END
    ) AS Negative_Cost_Records,

    ROUND(
        SUM(
            CASE
                WHEN BilledCost < 0 THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS Negative_Cost_Percentage

FROM cloud_billing

GROUP BY BillingCurrency;


-- =====================================================
-- QUERY 2: CLOUD PROVIDER COST CONTRIBUTION
-- =====================================================

SELECT
    cb1.BillingCurrency,

    cb1.ProviderName,

    COUNT(*) AS Total_Records,

    ROUND(SUM(cb1.BilledCost), 4)
        AS Total_Billed_Cost,

    ROUND(SUM(cb1.EffectiveCost), 4)
        AS Total_Effective_Cost,

    ROUND(
        SUM(cb1.BilledCost) * 100.0 /
        NULLIF(
            (
                SELECT SUM(cb2.BilledCost)
                FROM cloud_billing cb2
                WHERE cb2.BillingCurrency =
                      cb1.BillingCurrency
            ),
            0
        ),
        4
    ) AS Cost_Contribution_Percentage

FROM cloud_billing cb1

GROUP BY
    cb1.BillingCurrency,
    cb1.ProviderName

ORDER BY
    cb1.BillingCurrency,
    Total_Billed_Cost DESC;



-- =====================================================
-- QUERY 3: CLOUD SERVICE COST ANALYSIS
-- =====================================================

SELECT
    BillingCurrency,

    ProviderName,

    ServiceName,

    COUNT(*) AS Total_Records,

    ROUND(SUM(BilledCost), 4)
        AS Total_Billed_Cost,

    ROUND(SUM(EffectiveCost), 4)
        AS Total_Effective_Cost,

    ROUND(AVG(BilledCost), 4)
        AS Average_Billed_Cost_Per_Record

FROM cloud_billing

GROUP BY
    BillingCurrency,
    ProviderName,
    ServiceName

ORDER BY
    Total_Billed_Cost DESC

LIMIT 10;


-- =====================================================
-- QUERY 4: CLOUD COST PER CONSUMED UNIT
-- =====================================================

SELECT
    BillingCurrency,

    ProviderName,

    ServiceName,

    ConsumedUnit,

    COUNT(*) AS Total_Records,

    ROUND(SUM(ConsumedQuantity), 4)
        AS Total_Consumed_Quantity,

    ROUND(SUM(BilledCost), 4)
        AS Total_Billed_Cost,

    ROUND(
        SUM(BilledCost) / NULLIF(SUM(ConsumedQuantity), 0),
        6
    ) AS Cost_Per_Consumed_Unit

FROM cloud_billing

WHERE
    ConsumedQuantity IS NOT NULL
    AND ConsumedQuantity > 0
    AND ConsumedUnit IS NOT NULL

GROUP BY
    BillingCurrency,
    ProviderName,
    ServiceName,
    ConsumedUnit

ORDER BY
    Cost_Per_Consumed_Unit DESC;



-- =====================================================
-- QUERY 5: CLOUD RESOURCE-LEVEL COST ANALYSIS
-- =====================================================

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

    ROUND(SUM(BilledCost), 4)
        AS Total_Billed_Cost,

    ROUND(SUM(EffectiveCost), 4)
        AS Total_Effective_Cost

FROM cloud_billing

WHERE
    ResourceId IS NOT NULL
    AND TRIM(ResourceId) <> ''

GROUP BY
    BillingCurrency,
    ProviderName,
    ServiceName,
    ResourceId,
    ResourceName

ORDER BY
    Total_Billed_Cost DESC

LIMIT 10;



-- =====================================================
-- QUERY 6: OVERALL RETAIL UNIT ECONOMICS
-- =====================================================

SELECT

    COUNT(*) AS Total_Sales_Records,

    ROUND(SUM(LineRevenue), 2)
        AS Total_Sales_Revenue_GBP,

    SUM(Quantity) AS Total_Quantity_Sold,

    COUNT(DISTINCT InvoiceNo)
        AS Total_Sales_Invoices,

    COUNT(DISTINCT CustomerID)
        AS Identified_Customers,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(COUNT(DISTINCT InvoiceNo), 0),
        2
    ) AS Average_Order_Value_GBP,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(SUM(Quantity), 0),
        2
    ) AS Average_Selling_Price_GBP,

    ROUND(
        SUM(
            CASE
                WHEN CustomerID IS NOT NULL
                THEN LineRevenue
                ELSE 0
            END
        ) /
        NULLIF(COUNT(DISTINCT CustomerID), 0),
        2
    ) AS Average_Revenue_Per_Customer_GBP

FROM retail_transactions

WHERE IsValidPositiveSale = 1;



-- =====================================================
-- QUERY 7: RETAIL PRODUCT-LEVEL UNIT ECONOMICS
-- =====================================================

SELECT

    StockCode,

    Description,

    COUNT(*) AS Total_Sales_Records,

    SUM(Quantity) AS Total_Quantity_Sold,

    COUNT(DISTINCT InvoiceNo)
        AS Total_Invoices,

    ROUND(SUM(LineRevenue), 2)
        AS Total_Product_Revenue_GBP,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(SUM(Quantity), 0),
        2
    ) AS Average_Selling_Price_GBP

FROM retail_transactions

WHERE
    IsValidPositiveSale = 1

GROUP BY
    StockCode,
    Description

ORDER BY
    Total_Product_Revenue_GBP DESC

LIMIT 10;


-- =====================================================
-- QUERY 8: RETAIL CUSTOMER-LEVEL UNIT ECONOMICS
-- =====================================================

SELECT

    CustomerID,

    COUNT(*) AS Total_Sales_Records,

    COUNT(DISTINCT InvoiceNo)
        AS Total_Invoices,

    SUM(Quantity)
        AS Total_Quantity_Purchased,

    ROUND(SUM(LineRevenue), 2)
        AS Total_Customer_Revenue_GBP,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(COUNT(DISTINCT InvoiceNo), 0),
        2
    ) AS Average_Order_Value_GBP

FROM retail_transactions

WHERE
    IsValidPositiveSale = 1
    AND CustomerID IS NOT NULL
    AND TRIM(CustomerID) <> ''

GROUP BY
    CustomerID

ORDER BY
    Total_Customer_Revenue_GBP DESC

LIMIT 10;


-- =====================================================
-- QUERY 9: RETAIL COUNTRY-LEVEL UNIT ECONOMICS
-- =====================================================

SELECT

    Country,

    COUNT(*) AS Total_Sales_Records,

    COUNT(DISTINCT InvoiceNo)
        AS Total_Invoices,

    COUNT(DISTINCT CustomerID)
        AS Identified_Customers,

    SUM(Quantity)
        AS Total_Quantity_Sold,

    ROUND(SUM(LineRevenue), 2)
        AS Total_Revenue_GBP,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(COUNT(DISTINCT InvoiceNo), 0),
        2
    ) AS Average_Order_Value_GBP

FROM retail_transactions

WHERE IsValidPositiveSale = 1

GROUP BY Country

ORDER BY Total_Revenue_GBP DESC

LIMIT 10;


-- =====================================================
-- QUERY 10: MONTHLY RETAIL UNIT ECONOMICS
-- =====================================================

SELECT

    DATE_FORMAT(InvoiceDate, '%Y-%m')
        AS Sales_Month,

    COUNT(*) AS Total_Sales_Records,

    COUNT(DISTINCT InvoiceNo)
        AS Total_Invoices,

    SUM(Quantity)
        AS Total_Quantity_Sold,

    ROUND(SUM(LineRevenue), 2)
        AS Monthly_Revenue_GBP,

    ROUND(
        SUM(LineRevenue) /
        NULLIF(COUNT(DISTINCT InvoiceNo), 0),
        2
    ) AS Average_Order_Value_GBP

FROM retail_transactions

WHERE IsValidPositiveSale = 1

GROUP BY
    DATE_FORMAT(InvoiceDate, '%Y-%m')

ORDER BY
    Sales_Month ASC;


-- =====================================================
-- QUERY 11: RETAIL RETURNS AND CANCELLATIONS
-- =====================================================

SELECT

    -- Return information
    (
        SELECT COUNT(*)
        FROM retail_transactions
        WHERE IsReturn = 1
          AND IsCancelled = 0
    ) AS Return_Records,

    (
        SELECT ABS(COALESCE(SUM(Quantity), 0))
        FROM retail_transactions
        WHERE IsReturn = 1
          AND IsCancelled = 0
    ) AS Returned_Quantity,

    -- Check whether return monetary values are available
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
            WHERE IsReturn = 1
              AND IsCancelled = 0
        )
    END AS Returned_Revenue_Value_GBP,

    -- Return record incidence
    ROUND(
        (
            SELECT COUNT(*)
            FROM retail_transactions
            WHERE IsReturn = 1
              AND IsCancelled = 0
        ) * 100.0 /
        NULLIF(
            (
                SELECT COUNT(*)
                FROM retail_transactions
                WHERE IsValidPositiveSale = 1
            ), 0
        ),
        2
    ) AS Return_Record_Incidence_Percentage,

    -- Quantity-based return rate
    ROUND(
        (
            SELECT ABS(SUM(Quantity))
            FROM retail_transactions
            WHERE IsReturn = 1
              AND IsCancelled = 0
        ) * 100.0 /
        NULLIF(
            (
                SELECT SUM(Quantity)
                FROM retail_transactions
                WHERE IsValidPositiveSale = 1
            ), 0
        ),
        2
    ) AS Quantity_Return_Rate_Percentage,

    -- Cancellation information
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

    -- Cancellation rate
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
        ),
        2
    ) AS Cancellation_Rate_Percentage;
