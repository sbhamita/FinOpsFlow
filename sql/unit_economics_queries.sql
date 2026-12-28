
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