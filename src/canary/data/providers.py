"""Data providers — abstract base + YFinance implementation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from canary.data.cache import read_cache, write_cache
from canary.data.schemas import OHLCV_COLUMNS, validate_ohlcv


class DataProvider(ABC):
    """Abstract interface for fetching OHLCV data."""

    @abstractmethod
    def fetch(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        """Return OHLCV DataFrame with DatetimeIndex."""
        ...


class YFinanceProvider(DataProvider):
    """Fetches OHLCV data via yfinance with parquet caching."""

    def fetch(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        cached = read_cache(ticker)

        if cached is not None and not cached.empty:
            cache_start = cached.index.min().date()
            cache_end = cached.index.max().date()

            if cache_start <= start and cache_end >= end - timedelta(days=1):
                return cached.loc[str(start) : str(end)][OHLCV_COLUMNS]

        df = self._download(ticker, start, end)
        validate_ohlcv(df)

        if cached is not None and not cached.empty:
            df = pd.concat([cached, df])
            df = df[~df.index.duplicated(keep="last")]
            df = df.sort_index()

        write_cache(ticker, df)
        return df.loc[str(start) : str(end)][OHLCV_COLUMNS]

    def _download(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        raw = yf.download(
            ticker,
            start=start.isoformat(),
            end=end.isoformat(),
            progress=False,
            auto_adjust=True,
        )
        if raw.empty:
            raise ValueError(f"No data returned for {ticker}")

        # yfinance may return MultiIndex columns for single ticker
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.droplevel("Ticker")

        return raw[OHLCV_COLUMNS]
