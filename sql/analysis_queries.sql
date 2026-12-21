-- =========================================================

--  SQL ANALYSIS AND BUSINESS QUERIES
-- Database: finopsflow
-- =========================================================

USE finopsflow;


-- =========================================================
-- PART A: CLOUD BILLING ANALYSIS
-- =========================================================

-- QUERY 1: Total cloud cost by provider

SELECT
    ProviderName,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 4) AS total_billed_cost,
    ROUND(SUM(EffectiveCost), 4) AS total_effective_cost
FROM cloud_billing
GROUP BY ProviderName
ORDER BY total_billed_cost DESC;


-- QUERY 2: Cloud cost by service

SELECT
    ServiceName,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 4) AS total_billed_cost
FROM cloud_billing
GROUP BY ServiceName
ORDER BY total_billed_cost DESC
LIMIT 10;


-- QUERY 3: Cloud cost by region

SELECT
    RegionName,
    ROUND(SUM(BilledCost), 4) AS total_billed_cost
FROM cloud_billing
GROUP BY RegionName
ORDER BY total_billed_cost DESC;

