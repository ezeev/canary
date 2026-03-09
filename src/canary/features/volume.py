"""Volume indicators: On-Balance Volume (OBV)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def calc_obv(df: pd.DataFrame) -> pd.Series:
    """Calculate On-Balance Volume."""
    close = df["Close"]
    volume = df["Volume"]
    direction = np.sign(close.diff())
    obv = (direction * volume).cumsum()
    obv.name = "OBV"
    return obv
