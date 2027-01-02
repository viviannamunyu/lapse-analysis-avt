"""Canonicalise AVT monthly snapshots and run data-quality checks."""
import pandas as pd

REQUIRED = [
    "Policy Number", "Product Type", "Policy Start Date", "Policy End Date",
    "Valuation Date", "Policy Status", "Sum Assured", "Annual Premium",
    "Premium Frequency", "Premium Due Date", "Last Premium Paid Date",
    "Outstanding Premium", "Policy Duration", "Customer Age", "Gender",
    "Agent/Broker",
]
DATE_COLUMNS = [
    "Policy Start Date", "Policy End Date", "Valuation Date",
    "Premium Due Date", "Last Premium Paid Date",
]
NUMERIC_COLUMNS = [
    "Sum Assured", "Annual Premium", "Outstanding Premium",
    "Policy Duration", "Customer Age",
]


def clean_snapshot(frame: pd.DataFrame, allow_duplicate_policy_month=False):
    data = frame.copy()
    data.columns = [str(c).strip() for c in data.columns]
    missing = [column for column in REQUIRED if column not in data.columns]
    if missing:
        raise ValueError(f"Source file is missing required columns: {missing}")

    data["Policy Number"] = data["Policy Number"].astype("string").str.strip()
    data["Policy Status"] = data["Policy Status"].astype("string").str.strip().str.upper()
    for column in ["Product Type", "Premium Frequency", "Gender", "Agent/Broker"]:
        data[column] = data[column].astype("string").str.strip()

    for column in DATE_COLUMNS:
        data[column] = pd.to_datetime(data[column], errors="coerce", dayfirst=False)
    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    issues = []
    if data["Policy Number"].isna().any() or data["Policy Number"].eq("").any():
        issues.append("Rows with missing policy numbers")
    if data["Valuation Date"].isna().any():
        issues.append("Rows with invalid valuation dates")
    if data["Policy Number"].duplicated(keep=False).any() and not allow_duplicate_policy_month:
        issues.append("Duplicate policy numbers within this monthly snapshot")

    invalid_dates = data["Policy Start Date"].notna() & data["Valuation Date"].notna() & (
        data["Policy Start Date"] > data["Valuation Date"]
    )
    if invalid_dates.any():
        issues.append("Policy start date occurs after valuation date")
    if (data[["Sum Assured", "Annual Premium", "Outstanding Premium"]].dropna() < 0).any().any():
        issues.append("Negative financial values detected")

    if issues:
        raise ValueError("; ".join(issues))

    data["valuation_year"] = data["Valuation Date"].dt.year.astype("int16")
    data["valuation_month"] = data["Valuation Date"].dt.month.astype("int8")
    return data
