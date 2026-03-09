"""Tests for regime features."""

from canary.features.regime import calc_sma_cross, calc_zscore
from tests.conftest import make_synthetic_ohlcv


def test_calc_sma_cross():
    df = make_synthetic_ohlcv(days=300)
    cross = calc_sma_cross(df["Close"])
    assert len(cross) == len(df)
    # Values should be -1, 0, or 1
    assert set(cross.dropna().unique()).issubset({-1.0, 0.0, 1.0})


def test_calc_zscore():
    df = make_synthetic_ohlcv(days=200)
    z = calc_zscore(df["Close"])
    assert len(z) == len(df)
    # Z-scores should be roughly centered
    valid = z.dropna()
    assert abs(valid.mean()) < 1.0
