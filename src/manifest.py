"""Build and maintain a simple manifest of monthly AVT source files."""
from pathlib import Path
import pandas as pd
from src.io_utils import discover_source_files, read_source_file

MANIFEST_COLUMNS = ["file_path", "file_name", "extension", "valuation_date", "row_count", "status"]


def build_manifest(raw_root: str, output_path: str) -> pd.DataFrame:
    rows = []
    for path in discover_source_files(raw_root):
        try:
            frame = read_source_file(path)
            if "Valuation Date" not in frame.columns:
                raise ValueError("Missing 'Valuation Date' column")
            dates = pd.to_datetime(frame["Valuation Date"], errors="coerce").dropna()
            if dates.empty:
                raise ValueError("No valid valuation dates")
            unique_dates = sorted(dates.dt.normalize().unique())
            rows.append({
                "file_path": str(path),
                "file_name": path.name,
                "extension": path.suffix.lower(),
                "valuation_date": pd.Timestamp(unique_dates[-1]).date().isoformat(),
                "row_count": len(frame),
                "status": "ok" if len(unique_dates) == 1 else "warning_multiple_valuation_dates",
            })
        except Exception as exc:
            rows.append({
                "file_path": str(path), "file_name": path.name,
                "extension": path.suffix.lower(), "valuation_date": "",
                "row_count": 0, "status": f"error: {exc}",
            })
    manifest = pd.DataFrame(rows, columns=MANIFEST_COLUMNS)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(output, index=False)
    return manifest
