"""Generate deterministic synthetic AVT data for safe demonstrations."""
from pathlib import Path
import numpy as np
import pandas as pd


def generate_demo(output="data/raw/demo_avt.csv", months=24, policies=80):
    rng = np.random.default_rng(42)
    valuations = pd.date_range("2023-01-31", periods=months, freq="ME")
    rows = []
    for p in range(policies):
        policy = f"DEMO-{p+1:04d}"
        inception = pd.Timestamp("2020-01-01") + pd.Timedelta(days=int(rng.integers(0, 1000)))
        lapse_month = int(rng.integers(4, months)) if p % 5 == 0 else months + 1
        for m, valuation in enumerate(valuations):
            status = "Lapsed" if m >= lapse_month else "Active"
            premium = float(rng.integers(8000, 60000))
            rows.append({
                "Policy Number": policy, "Product Type": ["Life","Education","Endowment"][p % 3],
                "Policy Start Date": inception.date().isoformat(),
                "Policy End Date": (inception + pd.DateOffset(years=15)).date().isoformat(),
                "Valuation Date": valuation.date().isoformat(), "Policy Status": status,
                "Sum Assured": float(rng.integers(200000, 5000000)),
                "Annual Premium": premium, "Premium Frequency": ["Monthly","Quarterly","Annually"][p % 3],
                "Premium Due Date": (valuation + pd.Timedelta(days=15)).date().isoformat(),
                "Last Premium Paid Date": (valuation - pd.Timedelta(days=5 if status == "Active" else 100)).date().isoformat(),
                "Outstanding Premium": 0.0 if status == "Active" else premium / 12,
                "Policy Duration": round((valuation-inception).days/365.25, 2),
                "Customer Age": int(rng.integers(21,66)), "Gender": ["Female","Male"][p%2],
                "Agent/Broker": f"Agent-{p%8+1:02d}",
            })
    frame = pd.DataFrame(rows)
    path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    print(f"Wrote {len(frame):,} synthetic records to {path}")
    return frame


if __name__ == "__main__":
    generate_demo()
