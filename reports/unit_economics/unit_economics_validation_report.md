# FinOpsFlow - Unit Economics Validation Report

## 1. Objective

Validate the consistency of unit economics metrics
calculated using Python and MySQL.

## 2. Cloud Unit Economics Validation

- Total billing records: 1,000
- Total billed cost: $20.5202
- Total effective cost: $14.9765
- Negative cost records: 13
- AWS cost contribution: 87.7507%

**Result:** Python and SQL results match.

## 3. Retail Unit Economics Validation

- Valid sales records: 524,878
- Total sales revenue: £10,642,110.80
- Total quantity sold: 5,572,420
- Total sales invoices: 19,960
- Identified customers: 4,338
- Average order value: £533.17
- Average selling price: £1.91

**Result:** Python and SQL results match.

## 4. Returns and Cancellation Validation

- Return records: 1,336
- Returned quantity: 206,957
- Return record incidence: 0.25%
- Quantity return rate: 3.71%
- Cancelled records: 9,251
- Cancelled invoices: 3,836
- Cancellation rate: 14.81%

Return monetary value is unavailable because the
non-cancelled return records have zero unit prices.

## 5. Data Quality Observations

1. Some cloud resource IDs occur only once.
2. Cloud consumption units differ between services.
3. Small consumption quantities can produce unusually
   high cost-per-unit ratios.
4. Postage and manual entries appear in retail product
   revenue rankings.
5. An unusually large quantity exists for
   PAPER CRAFT, LITTLE BIRDIE.
6. Return monetary values cannot be calculated reliably
   from the available return records.

## 6. Final Conclusion

The main Python and MySQL unit economics metrics
are consistent.

The SQL automation successfully executes 11 queries
and exports 11 CSV reports.

Eight visualizations have been generated.

Phase 5 unit economics implementation and validation
are complete, subject to the documented data limitations.