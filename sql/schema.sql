-- ==========================================
--  DATABASE SCHEMA
-- ==========================================

USE finopsflow;

-- ==========================================
-- TABLE 1: CLOUD BILLING
-- ==========================================

CREATE TABLE IF NOT EXISTS cloud_billing (

    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    AvailabilityZone VARCHAR(100),
    BilledCost DECIMAL(20,10),
    BillingAccountId VARCHAR(255),
    BillingAccountName VARCHAR(255),
    BillingCurrency VARCHAR(10),
    BillingPeriodEnd DATETIME,
    BillingPeriodStart DATETIME,
    ChargeCategory VARCHAR(100),
    ChargeDescription TEXT,
    ChargeFrequency VARCHAR(100),
    ChargePeriodEnd DATETIME,
    ChargePeriodStart DATETIME,

    CommitmentDiscountCategory VARCHAR(100),
    CommitmentDiscountId VARCHAR(255),
    CommitmentDiscountStatus VARCHAR(100),
    CommitmentDiscountType VARCHAR(100),

    ConsumedQuantity DECIMAL(20,10),
    ConsumedUnit VARCHAR(100),
    ContractedCost DECIMAL(20,10),
    ContractedUnitPrice DECIMAL(20,10),
    EffectiveCost DECIMAL(20,10),

    InvoiceIssuerName VARCHAR(255),
    ListCost DECIMAL(20,10),
    ListUnitPrice DECIMAL(20,10),
    PricingCategory VARCHAR(100),
    PricingQuantity DECIMAL(20,10),
    PricingUnit VARCHAR(100),

    ProviderName VARCHAR(100),
    PublisherName VARCHAR(255),
    RegionId VARCHAR(100),
    RegionName VARCHAR(255),
    ResourceId VARCHAR(255),
    ResourceName VARCHAR(255),
    ResourceType VARCHAR(255),

    Id VARCHAR(255),
    ServiceName VARCHAR(255),
    SkuId VARCHAR(255),
    SkuPriceId VARCHAR(255),
    SubAccountId VARCHAR(255),
    SubAccountName VARCHAR(255),

    Tags TEXT,
    HasNegativeCost BOOLEAN DEFAULT FALSE,

    INDEX idx_provider (ProviderName),
    INDEX idx_service (ServiceName),
    INDEX idx_region (RegionName),
    INDEX idx_charge_date (ChargePeriodStart)
);


-- ==========================================
-- TABLE 2: RETAIL TRANSACTIONS
-- ==========================================

CREATE TABLE IF NOT EXISTS retail_transactions (

    transaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    InvoiceNo VARCHAR(50),
    StockCode VARCHAR(50),
    Description TEXT,
    Quantity DECIMAL(18,4),
    InvoiceDate DATETIME,
    UnitPrice DECIMAL(18,4),
    CustomerID VARCHAR(30),
    Country VARCHAR(100),

    IsCancelled BOOLEAN DEFAULT FALSE,
    IsReturn BOOLEAN DEFAULT FALSE,
    LineRevenue DECIMAL(20,4),
    NeedsReview BOOLEAN DEFAULT FALSE,
    IsValidPositiveSale BOOLEAN DEFAULT FALSE,

    INDEX idx_invoice (InvoiceNo),
    INDEX idx_product (StockCode),
    INDEX idx_customer (CustomerID),
    INDEX idx_country (Country),
    INDEX idx_invoice_date (InvoiceDate)
);


-- ==========================================
-- END OF DATABASE SCHEMA
-- ==========================================
