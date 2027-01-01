# Methodology and actuarial assumptions

## Lapse event
A lapse is inferred when a policy moves from a non-lapsed status in one monthly observation to a configured lapsed status in a later observation. Only the first observed transition per policy is counted. The event date is the first valuation date showing Lapsed, not necessarily the exact contractual lapse date. Policies already Lapsed in the first available snapshot cannot be identified as new lapse events.

## Exposure denominator — confirmation required
Two operational methods are implemented in `config/config.yaml`:

- `active_at_period_start`: unique policies active in the latest snapshot on or before the reporting period start.
- `premium_due_in_period`: unique policies with a premium due date within the period and Active status in the latest observation by period end.

These are not a substitute for the insurer's approved actuarial definition. Confirm grace periods, cancellations, maturity, reinstatements, paid-up policies, premium holidays and single-premium contracts with the actuarial owner. A quarter is omitted when opening exposure cannot be established from available snapshots.

## Rate
Lapse rate (%) = newly lapsed policies / exposed policies × 100.

This is a policy-count rate. Premium-weighted and sum-assured-weighted lapse measures are different metrics.

## Data controls
Required columns, missing policy numbers, invalid valuation dates, duplicate policies per monthly snapshot, start dates after valuation dates and negative financial values are checked. Missing statuses or months are not silently imputed. Reinstatement and repeated lapse episodes require an approved event definition; the current implementation counts only the first observed lapse per policy over the supplied history.
