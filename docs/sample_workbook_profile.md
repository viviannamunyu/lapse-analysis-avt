# Uploaded sample workbook profile

The reviewed workbook is `Monthly_AVT_2026_12_31.xlsx`. It contains two sheets:

- `AVT_Data`: 12,000 policy-level records and 21 columns.
- `Portfolio_Summary`: 19 product/status aggregate rows.

## Observed data profile

- All 12,000 policy numbers are unique in this snapshot.
- Every policy has valuation date 2026-12-31.
- Status counts: Active 6,755; Matured 3,105; Lapsed 1,685; Cancelled 455.
- The sum of `Policy_Count` in `Portfolio_Summary` is 12,000 and matches the policy-level row count. Status totals also reconcile.
- The 455 missing Premium Due Dates occur on Cancelled policies; other statuses have populated due dates.
- All records use KES in the Currency field.

## Additional fields retained

Beyond the original 16 fields, `AVT_Data` contains Currency, Exposure Days, Exposure Years, Days Past Due and Actuarial Reserve (KES). The cleaning process retains extra source columns, so these fields are preserved in the monthly Parquet data.

## What this snapshot can and cannot support

This is one point-in-time valuation snapshot. It can support a portfolio profile, status distribution, arrears profile and reserve summaries. It cannot by itself identify the month a policy first lapsed, establish a quarterly lapse numerator and denominator, or calculate a 10-year trend. Those analyses require consecutive monthly snapshots and an approved exposure definition.

The workbook was inspected for project design; the confidential or user-provided workbook itself is not committed to this repository.
