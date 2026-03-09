"""OHLCV DataFrame schema definitions."""

from __future__ import annotations

OHLCV_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]

OHLCV_DTYPES = {
    "Open": "float64",
    "High": "float64",
    "Low": "float64",
    "Close": "float64",
    "Volume": "float64",
}


def validate_ohlcv(df: "pd.DataFrame") -> None:  # noqa: F821
    """Raise ValueError if df doesn't conform to OHLCV schema."""
    import pandas as pd

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Expected a pandas DataFrame")
    missing = set(OHLCV_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing OHLCV columns: {missing}")
    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("DataFrame index must be a DatetimeIndex")
