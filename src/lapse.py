"""Lapse event and exposure calculations.

Lapse events are inferred from the first observed monthly snapshot where a policy
has a lapsed status after a prior non-lapsed observation. This is an observed
transition date, not necessarily the contractual lapse date.
"""
import pandas as pd


def identify_lapse_events(history: pd.DataFrame, lapsed_statuses=("LAPSED",)):
    data = history.sort_values(["Policy Number", "Valuation Date"]).copy()
    data["is_lapsed"] = data["Policy Status"].astype(str).str.upper().isin(
        [s.upper() for s in lapsed_statuses]
    )
    previous = data.groupby("Policy Number")["is_lapsed"].shift(fill_value=False)
    first_observed_lapse = data["is_lapsed"] & ~previous
    events = data.loc[first_observed_lapse].copy()
    return events.drop_duplicates("Policy Number", keep="first")


def calculate_period_lapse(history: pd.DataFrame, start, end, exposure_method="active_at_period_start",
                           lapsed_statuses=("LAPSED",), active_statuses=("ACTIVE",)):
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if end < start:
        raise ValueError("Period end must not be before period start")
    data = history.copy()
    data["Valuation Date"] = pd.to_datetime(data["Valuation Date"])
    data = data[data["Valuation Date"] <= end]
    if data.empty:
        raise ValueError("No observations available up to the reporting period end")

    events = identify_lapse_events(data, lapsed_statuses)
    period_events = events[
        events["Valuation Date"].between(start, end, inclusive="both")
    ]
    numerator = period_events["Policy Number"].nunique()

    snapshots_at_start = data[data["Valuation Date"] <= start].sort_values("Valuation Date")
    if exposure_method == "active_at_period_start":
        if snapshots_at_start.empty:
            raise ValueError("No snapshot on or before period start; cannot calculate opening exposure")
        opening = snapshots_at_start.groupby("Policy Number", as_index=False).tail(1)
        exposed = opening[
            opening["Policy Status"].astype(str).str.upper().isin(
                [s.upper() for s in active_statuses]
            )
        ]["Policy Number"].nunique()
    elif exposure_method == "premium_due_in_period":
        latest = data.sort_values("Valuation Date").groupby("Policy Number", as_index=False).tail(1)
        due = pd.to_datetime(latest["Premium Due Date"], errors="coerce")
        eligible = latest[due.between(start, end, inclusive="both")]
        exposed = eligible[
            eligible["Policy Status"].astype(str).str.upper().isin(
                [s.upper() for s in active_statuses]
            )
        ]["Policy Number"].nunique()
    else:
        raise ValueError(f"Unsupported exposure method: {exposure_method}")

    rate = (100.0 * numerator / exposed) if exposed else float("nan")
    return {
        "period_start": start.date().isoformat(),
        "period_end": end.date().isoformat(),
        "lapsed_policies": int(numerator),
        "exposed_policies": int(exposed),
        "lapse_rate_pct": rate,
        "exposure_method": exposure_method,
    }
