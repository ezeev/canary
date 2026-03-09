"""Momentum indicators: ROC, KST Oscillator, cross-sectional ranking."""

from __future__ import annotations

import pandas as pd

from canary.config.defaults import (
    KST_ROC_PERIODS,
    KST_SIGNAL_PERIOD,
    KST_SMA_PERIODS,
    ROC_PERIODS_DAYS,
)


def calc_roc(close: pd.Series, period: int = ROC_PERIODS_DAYS[-1]) -> pd.Series:
    """Rate of Change as percentage over the given period."""
    return close.pct_change(periods=period) * 100


def calc_kst(close: pd.Series) -> tuple[pd.Series, pd.Series]:
    """KST Oscillator and its signal line.

    KST = weighted sum of 4 smoothed ROC values.
    Signal = SMA of KST.
    """
    rocs = []
    weights = [1, 2, 3, 4]
    for roc_period, sma_period in zip(KST_ROC_PERIODS, KST_SMA_PERIODS):
        roc = close.pct_change(periods=roc_period)
        smoothed = roc.rolling(window=sma_period).mean()
        rocs.append(smoothed)

    kst = sum(w * r for w, r in zip(weights, rocs))
    signal = kst.rolling(window=KST_SIGNAL_PERIOD).mean()
    return kst, signal


def calc_momentum_rank(
    ticker_dfs: dict[str, pd.DataFrame],
    period: int = ROC_PERIODS_DAYS[-1],
) -> dict[str, int]:
    """Rank tickers by 12-month momentum (1 = highest)."""
    mom_scores: dict[str, float] = {}
    for ticker, df in ticker_dfs.items():
        close = df["Close"]
        if len(close) >= period:
            mom_scores[ticker] = (close.iloc[-1] / close.iloc[-period] - 1) * 100
        else:
            mom_scores[ticker] = 0.0

    sorted_tickers = sorted(mom_scores, key=mom_scores.get, reverse=True)
    return {ticker: rank + 1 for rank, ticker in enumerate(sorted_tickers)}
