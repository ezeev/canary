"""Parquet-based data cache at ~/.cache/canary/."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

CACHE_DIR = Path.home() / ".cache" / "canary"


def _cache_path(ticker: str) -> Path:
    return CACHE_DIR / f"{ticker.upper()}.parquet"


def read_cache(ticker: str) -> pd.DataFrame | None:
    """Read cached parquet for ticker, or return None if not cached."""
    path = _cache_path(ticker)
    if not path.exists():
        return None
    return pd.read_parquet(path)


def write_cache(ticker: str, df: pd.DataFrame) -> None:
    """Write DataFrame to parquet cache."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(_cache_path(ticker))
