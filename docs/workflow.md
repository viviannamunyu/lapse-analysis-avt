# Operating workflow

1. Keep source files locally under `data/raw/`; nested year folders are supported.
2. Generate synthetic demo data with `python -m src.generate_demo`, or place authorised AVT exports under `data/raw/`.
3. Install dependencies with `pip install -r requirements.txt`.
4. Run `python -m src.main`.
5. Review the ingestion log, validation errors and skipped quarters before using results.
6. Import CSV files from `outputs/` into Power BI and refresh after new monthly files arrive.

The source index stores SHA-256 hashes. Unchanged source files whose Parquet outputs still exist are skipped during ingestion; new or changed files are validated and processed. Reports are regenerated from the monthly Parquet snapshots.

Never commit confidential policyholder data or generated outputs. The repository ignore rules exclude these directories.
