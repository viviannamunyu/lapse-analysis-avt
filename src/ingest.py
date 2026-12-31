"""Ingest raw monthly AVT files into validated Parquet snapshots."""
from pathlib import Path
import pandas as pd
from src.io_utils import discover_source_files, read_source_file
from src.cleaning import clean_snapshot


def ingest_all(raw_root: str, processed_root: str, allow_duplicate_policy_month=False):
    raw_files = discover_source_files(raw_root)
    if not raw_files:
        raise FileNotFoundError(f"No supported AVT files found under {raw_root!r}")
    processed_root = Path(processed_root)
    processed_root.mkdir(parents=True, exist_ok=True)
    summaries = []
    for path in raw_files:
        raw = read_source_file(path)
        clean = clean_snapshot(raw, allow_duplicate_policy_month=allow_duplicate_policy_month)
        dates = clean["Valuation Date"].dropna().dt.normalize().unique()
        if len(dates) != 1:
            raise ValueError(f"{path}: expected one monthly valuation date, found {len(dates)}")
        valuation = pd.Timestamp(dates[0])
        destination = processed_root / f"avt_{valuation:%Y_%m}.parquet"
        # Replace the month snapshot atomically after it has passed validation.
        temporary = destination.with_suffix(".tmp")
        clean.to_parquet(temporary, index=False)
        temporary.replace(destination)
        summaries.append({
            "source_file": str(path), "parquet_file": str(destination),
            "valuation_date": valuation.date().isoformat(), "rows": len(clean),
        })
    return pd.DataFrame(summaries)
