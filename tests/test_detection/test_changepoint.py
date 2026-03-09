"""Tests for changepoint detection."""

from canary.detection.changepoint import detect_changepoints
from tests.conftest import make_synthetic_ohlcv


def test_detect_changepoints_returns_list():
    df = make_synthetic_ohlcv(days=504)
    cps = detect_changepoints(df["Close"])
    assert isinstance(cps, list)
    for cp in cps:
        assert cp.kind in ("momentum", "volatility")
        assert cp.date  # non-empty
