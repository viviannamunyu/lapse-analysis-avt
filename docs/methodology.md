# Methodology and actuarial assumptions

## Lapse event
A lapse is inferred when a policy moves from a non-lapsed status in one monthly observation to a configured lapsed status in a later observation. Only the first observed transition per policy is counted. The event date is the first valuation date showing Lapsed, not necessarily the exact contractual lapse date. Policies already Lapsed in the first available snapshot cannot be identified as new lapse events.

## Exposure denominator — selected provisional method
The configured method is `premium_due_in_period`: count each unique policy when at least one monthly observation during the reporting quarter shows that it was Active and its Premium Due Date fell within that quarter.

A policy that is observed Active with a premium due during the quarter remains in the denominator even if it subsequently lapses later in the same quarter. This avoids excluding policies from exposure solely because the later lapse has changed their status by quarter-end.

This is an operational interpretation of the selected definition. Confirm with the actuarial owner how to treat grace periods, cancellations, maturity, reinstatements, paid-up policies, premium holidays, single-premium contracts and policies whose due date changes between monthly valuations. The data must contain sufficiently frequent and complete snapshots to identify eligibility.

## Rate
Lapse rate (%) = newly lapsed policies / exposed policies × 100.

This is a policy-count rate. Premium-weighted and sum-assured-weighted lapse measures are different metrics.

## Data controls
Required columns, missing policy numbers, invalid valuation dates, duplicate policies per monthly snapshot, start dates after valuation dates and negative financial values are checked. Missing statuses or months are not silently imputed. Reinstatement and repeated lapse episodes require an approved event definition; the current implementation counts only the first observed lapse per policy over the supplied history.
