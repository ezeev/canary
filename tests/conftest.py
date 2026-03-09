"""Shared test fixtures: synthetic OHLCV data, mock providers."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from canary.data.providers import DataProvider


def make_synthetic_ohlcv(
    days: int = 504,
    start_price: float = 100.0,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate synthetic OHLCV data with realistic characteristics."""
    rng = np.random.default_rng(seed)

    dates = pd.bdate_range(end=date.today(), periods=days)
    returns = rng.normal(0.0004, 0.012, size=days)
    close = start_price * np.exp(np.cumsum(returns))

    # Derive OHLCV from close
    spread = close * rng.uniform(0.005, 0.015, size=days)
    high = close + spread / 2
    low = close - spread / 2
    open_ = close + rng.normal(0, spread / 4)
    volume = rng.lognormal(mean=15, sigma=0.5, size=days)

    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=dates,
    )


class MockProvider(DataProvider):
    """In-memory provider for testing."""

    def __init__(self, data: dict[str, pd.DataFrame] | None = None):
        self._data = data or {}

    def add(self, ticker: str, df: pd.DataFrame) -> None:
        self._data[ticker] = df

    def fetch(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        if ticker not in self._data:
            raise ValueError(f"No mock data for {ticker}")
        df = self._data[ticker]
        return df.loc[str(start) : str(end)]


@pytest.fixture
def synthetic_ohlcv() -> pd.DataFrame:
    return make_synthetic_ohlcv()


@pytest.fixture
def mock_provider() -> MockProvider:
    provider = MockProvider()
    for ticker in ["SPY", "QQQ", "GLD", "BTCUSD"]:
        provider.add(ticker, make_synthetic_ohlcv(seed=hash(ticker) % 2**31))
    return provider
