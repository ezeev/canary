"""Regime detection features: SMA cross, z-score."""

from __future__ import annotations

import pandas as pd

from canary.config.defaults import SMA_FAST, SMA_SLOW, ZSCORE_WINDOW


def calc_sma_cross(
    close: pd.Series,
    fast: int = SMA_FAST,
    slow: int = SMA_SLOW,
) -> pd.Series:
    """SMA crossover signal: +1 when fast > slow, -1 when fast < slow, 0 at cross."""
    sma_fast = close.rolling(window=fast).mean()
    sma_slow = close.rolling(window=slow).mean()
    diff = sma_fast - sma_slow
    signal = pd.Series(0, index=close.index, dtype=float)
    signal[diff > 0] = 1.0
    signal[diff < 0] = -1.0
    return signal


def calc_zscore(close: pd.Series, window: int = ZSCORE_WINDOW) -> pd.Series:
    """Rolling z-score of price relative to its own moving window."""
    mean = close.rolling(window=window).mean()
    std = close.rolling(window=window).std()
    return (close - mean) / std
