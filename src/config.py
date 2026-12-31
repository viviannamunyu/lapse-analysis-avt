"""Configuration loading and validation."""
from pathlib import Path
import yaml


def load_config(path="config/config.yaml"):
    with Path(path).open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    method = config.get("lapse", {}).get("exposure_method")
    allowed = {"active_at_period_start", "premium_due_in_period"}
    if method not in allowed:
        raise ValueError(f"Unsupported exposure_method {method!r}. Choose one of {sorted(allowed)}.")
    return config
