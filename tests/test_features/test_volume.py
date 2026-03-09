"""Tests for volume indicators."""

from canary.features.volume import calc_obv
from tests.conftest import make_synthetic_ohlcv


def test_calc_obv():
    df = make_synthetic_ohlcv(days=100)
    obv = calc_obv(df)
    assert len(obv) == len(df)
    assert obv.name == "OBV"
