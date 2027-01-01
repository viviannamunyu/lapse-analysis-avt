"""Command-line entry point for the AVT lapse automation."""
from pathlib import Path
import pandas as pd
from src.config import load_config
from src.ingest import ingest_all
from src.manifest import build_manifest
from src.reporting import quarterly_report, segment_lapse_counts


def main():
    config = load_config()
    paths = config["paths"]
    lapse = config["lapse"]
    manifest = build_manifest(paths["raw_data"], paths["manifest"])
    print(f"Manifest contains {len(manifest)} source file(s).")

    summary = ingest_all(
        paths["raw_data"], paths["processed"],
        allow_duplicate_policy_month=config["processing"]["allow_duplicate_policy_month"],
    )
    print(summary[["source_file", "status"]].to_string(index=False))

    parquet_files = sorted(Path(paths["processed"]).glob("avt_*.parquet"))
    if not parquet_files:
        raise RuntimeError("No processed Parquet snapshots were created.")
    history = pd.concat([pd.read_parquet(file) for file in parquet_files], ignore_index=True)
    history = history.sort_values(["Valuation Date", "Policy Number"])
    Path(paths["outputs"]).mkdir(parents=True, exist_ok=True)
    history.to_parquet(Path(paths["outputs"]) / "policy_history.parquet", index=False)

    quarterly = quarterly_report(
        history, Path(paths["outputs"]) / "quarterly",
        lapse["exposure_method"], lapse["lapsed_statuses"], lapse["active_statuses"],
    )
    segment_lapse_counts(history, Path(paths["outputs"]) / "segments", lapse["lapsed_statuses"])
    print(f"Created {len(quarterly)} quarterly report row(s).")
    print(f"Outputs saved under {paths['outputs']}/")


if __name__ == "__main__":
    main()
