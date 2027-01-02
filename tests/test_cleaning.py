import pandas as pd
import pytest
from src.cleaning import clean_snapshot


def row():
    return {"Policy Number":"X1","Product Type":"Life","Policy Start Date":"2020-01-01",
    "Policy End Date":"2030-01-01","Valuation Date":"2024-01-31","Policy Status":"Active",
    "Sum Assured":100000,"Annual Premium":12000,"Premium Frequency":"Monthly",
    "Premium Due Date":"2024-02-01","Last Premium Paid Date":"2024-01-01",
    "Outstanding Premium":0,"Policy Duration":4,"Customer Age":30,"Gender":"Female",
    "Agent/Broker":"A1"}


def test_normalises_status():
    assert clean_snapshot(pd.DataFrame([row()])).loc[0,"Policy Status"] == "ACTIVE"


def test_missing_required_column_rejected():
    record=row(); record.pop("Policy Number")
    with pytest.raises(ValueError, match="missing required columns"):
        clean_snapshot(pd.DataFrame([record]))


def test_duplicate_policy_rejected():
    with pytest.raises(ValueError, match="Duplicate policy"):
        clean_snapshot(pd.DataFrame([row(),row()]))
