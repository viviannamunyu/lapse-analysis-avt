import pandas as pd
from src.lapse import identify_lapse_events, calculate_period_lapse


def sample_history():
    return pd.DataFrame([
        {"Policy Number":"A", "Valuation Date":"2024-01-31", "Policy Status":"ACTIVE",
         "Premium Due Date":"2024-02-15"},
        {"Policy Number":"B", "Valuation Date":"2024-01-31", "Policy Status":"ACTIVE",
         "Premium Due Date":"2024-02-15"},
        {"Policy Number":"A", "Valuation Date":"2024-02-29", "Policy Status":"LAPSED",
         "Premium Due Date":"2024-02-15"},
        {"Policy Number":"B", "Valuation Date":"2024-02-29", "Policy Status":"ACTIVE",
         "Premium Due Date":"2024-03-15"},
        {"Policy Number":"A", "Valuation Date":"2024-03-31", "Policy Status":"LAPSED",
         "Premium Due Date":"2024-02-15"},
        {"Policy Number":"B", "Valuation Date":"2024-03-31", "Policy Status":"LAPSED",
         "Premium Due Date":"2024-03-15"},
    ])


def test_repeated_lapsed_status_counts_once():
    events = identify_lapse_events(sample_history())
    assert events["Policy Number"].tolist() == ["A", "B"]


def test_active_at_start_rate():
    result = calculate_period_lapse(
        sample_history(), "2024-01-31", "2024-03-31",
        exposure_method="active_at_period_start"
    )
    assert result["lapsed_policies"] == 2
    assert result["exposed_policies"] == 2
    assert result["lapse_rate_pct"] == 100.0


def test_invalid_period_rejected():
    try:
        calculate_period_lapse(sample_history(), "2024-04-01", "2024-03-01")
    except ValueError:
        return
    raise AssertionError("Expected ValueError")
