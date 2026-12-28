# FinOpsFlow – Unit Economics Metric Definitions

## Phase 5: Unit Economics Analysis

### 1. Project Objective

Analyze cloud cost efficiency and retail business
performance using separate datasets.

The cloud billing and retail datasets are independent.
No direct relationship between cloud expenses and
retail transactions is assumed.

### 2. Cloud Unit Economics

Source Table: cloud_billing

| Metric | Calculation |
|---|---|
| Total Billed Cost | SUM(BilledCost) |
| Total Effective Cost | SUM(EffectiveCost) |
| Average Cost per Record | SUM(BilledCost) / COUNT(*) |
| Cost per Consumed Unit | BilledCost / ConsumedQuantity |
| Provider Cost Contribution | Provider Cost / Total Cost * 100 |
| Negative Cost Percentage | Negative Records / Total Records * 100 |

Business Rules:
- Retain negative costs for analysis.
- Exclude NULL and zero quantities from unit-cost calculations.
- Group consumed quantities by compatible units.
- Do not combine different currencies.
- Analyze providers and services separately.

Currency: USD

### 3. Retail Unit Economics

Source Table: retail_transactions

| Metric | Calculation |
|---|---|
| Total Sales Revenue | SUM(LineRevenue) for valid sales |
| Average Order Value | Total Sales Revenue / Distinct Invoices |
| Revenue per Customer | Customer Revenue / Identified Customers |
| Product Revenue | SUM(LineRevenue) by StockCode |
| Average Selling Price | Revenue / Quantity Sold |
| Return Rate | Return Records / Valid Sales Records * 100 |
| Cancellation Rate | Cancelled Records / All Records * 100 |

Business Rules:
- Use IsValidPositiveSale = TRUE for sales metrics.
- Exclude cancelled records from return calculations.
- Analyze returns separately from sales.
- Exclude NULL CustomerID from customer-level metrics.
- Identify postage and manual entries separately from physical products.

Currency: GBP

### 4. Dataset Limitations

- Cloud billing data covers September 2024.
- Retail transaction data covers December 2010 through December 2011.
- These datasets are unrelated.
- Actual cloud cost per customer or retail order cannot be calculated.
- Synthetic datasets are not matched to the actual cloud billing or retail transactions.

### 5. Expected Outputs

Cloud:
- Cloud unit cost report
- Provider cost contribution report
- Service cost efficiency report
- Resource cost report

Retail:
- Average order value report
- Customer revenue report
- Product revenue report
- Return and cancellation report
