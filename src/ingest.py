"""Incrementally ingest raw monthly AVT files into validated Parquet snapshots."""
from pathlib import Path
import hashlib
import json
import pandas as pd
from src.io_utils import discover_source_files, read_source_file
from src.cleaning import clean_snapshot


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ingest_all(raw_root: str, processed_root: str, allow_duplicate_policy_month=False):
    raw_files = discover_source_files(raw_root)
    if not raw_files:
        raise FileNotFoundError(f"No supported AVT files found under {raw_root!r}")
    processed_root = Path(processed_root)
    processed_root.mkdir(parents=True, exist_ok=True)
    state_path = processed_root / ".source_index.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    summaries, new_state = [], dict(state)

    for path in raw_files:
        key, fingerprint = str(path.resolve()), _sha256(path)
        if state.get(key, {}).get("sha256") == fingerprint:
            destination = processed_root / state[key]["parquet_file"]
            if destination.exists():
                summaries.append({"source_file": str(path), "parquet_file": str(destination),
                                  "valuation_date": state[key]["valuation_date"],
                                  "rows": state[key]["rows"], "status": "unchanged_skipped"})
                continue

        raw = read_source_file(path)
        clean = clean_snapshot(raw, allow_duplicate_policy_month=allow_duplicate_policy_month)
        dates = clean["Valuation Date"].dropna().dt.normalize().unique()
        if len(dates) != 1:
            raise ValueError(f"{path}: expected one monthly valuation date, found {len(dates)}")
        valuation = pd.Timestamp(dates[0])
        destination = processed_root / f"avt_{valuation:%Y_%m}.parquet"
        temporary = destination.with_suffix(".tmp")
        clean.to_parquet(temporary, index=False)
        temporary.replace(destination)
        new_state[key] = {"sha256": fingerprint, "parquet_file": destination.name,
                          "valuation_date": valuation.date().isoformat(), "rows": len(clean)}
        summaries.append({"source_file": str(path), "parquet_file": str(destination),
                          "valuation_date": valuation.date().isoformat(), "rows": len(clean),
                          "status": "processed"})

    state_path.write_text(json.dumps(new_state, indent=2), encoding="utf-8")
    return pd.DataFrame(summaries)
