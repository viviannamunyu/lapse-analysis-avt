"""Quarterly and segment reporting tables and charts."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from src.lapse import calculate_period_lapse


def quarterly_report(history, output_dir, exposure_method, lapsed_statuses=("LAPSED",),
                     active_statuses=("ACTIVE",)):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    dates = pd.to_datetime(history["Valuation Date"])
    first, last = dates.min(), dates.max()
    quarters = pd.period_range(first.to_period("Q"), last.to_period("Q"), freq="Q")
    rows, skipped = [], []
    for quarter in quarters:
        start, end = quarter.start_time, quarter.end_time.normalize()
        if end > last:
            continue
        try:
            rows.append(calculate_period_lapse(
                history, start, end, exposure_method, lapsed_statuses, active_statuses
            ))
        except ValueError as exc:
            skipped.append({"quarter": str(quarter), "reason": str(exc)})
    result = pd.DataFrame(rows)
    result.to_csv(output / "quarterly_lapse_summary.csv", index=False)
    pd.DataFrame(skipped, columns=["quarter", "reason"]).to_csv(
        output / "quarters_skipped.csv", index=False
    )
    if not result.empty:
        ax = result.plot(x="period_end", y="lapse_rate_pct", marker="o", legend=False,
                         title="Quarterly lapse rate")
        ax.set_xlabel("Quarter end")
        ax.set_ylabel("Lapse rate (%)")
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        plt.savefig(output / "quarterly_lapse_rate.png", dpi=160)
        plt.close()
    return result


def segment_lapse_counts(history, output_dir, lapsed_statuses=("LAPSED",)):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    from src.lapse import identify_lapse_events
    events = identify_lapse_events(history, lapsed_statuses)
    results = {}
    for column, filename in [
        ("Product Type", "lapses_by_product.csv"),
        ("Premium Frequency", "lapses_by_premium_frequency.csv"),
        ("Agent/Broker", "lapses_by_agent_broker.csv"),
        ("Gender", "lapses_by_gender.csv"),
    ]:
        if column in events:
            table = events.groupby(column, dropna=False).agg(
                lapsed_policies=("Policy Number", "nunique"),
                annual_premium=("Annual Premium", "sum"),
                sum_assured=("Sum Assured", "sum"),
                outstanding_premium=("Outstanding Premium", "sum"),
            ).reset_index()
            table.to_csv(output / filename, index=False)
            results[column] = table
    return results
