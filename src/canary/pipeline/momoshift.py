"""Pipeline orchestrator: data → features → detection → forecast → signals."""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from canary.config.defaults import RECENT_WINDOW
from canary.data.providers import YFinanceProvider
from canary.strategy.signals import MomoShiftReport


def run_momoshift(
    tickers: list[str],
    lookback: int = 252,
    forecast: bool = False,
) -> list[MomoShiftReport]:
    """Run the full momoshift pipeline for all tickers."""
    provider = YFinanceProvider()
    end = date.today()
    # Fetch extra data for indicator warmup
    start = end - timedelta(days=int(lookback * 1.8))

    # Fetch data for all tickers
    ticker_dfs: dict[str, pd.DataFrame] = {}
    for ticker in tickers:
        ticker_dfs[ticker] = provider.fetch(ticker, start, end)

    # Import pipeline stages
    from canary.features.momentum import calc_kst, calc_momentum_rank, calc_roc
    from canary.features.regime import calc_sma_cross, calc_zscore
    from canary.features.volume import calc_obv
    from canary.detection.changepoint import detect_changepoints
    from canary.detection.hmm import fit_regime_model
    from canary.strategy.rules import (
        hmm_regime_signal,
        kst_crossover_signal,
        sma_cross_signal,
        zscore_signal,
    )
    from canary.strategy.signals import aggregate_signals, Signal

    # Cross-sectional momentum ranking
    mom_ranks = calc_momentum_rank(ticker_dfs)

    reports: list[MomoShiftReport] = []

    for ticker in tickers:
        df = ticker_dfs[ticker]
        close = df["Close"]

        # Features
        roc = calc_roc(close)
        kst, kst_signal = calc_kst(close)
        obv = calc_obv(df)
        sma_cross = calc_sma_cross(close)
        zscore = calc_zscore(close)

        # Detection
        changepoints = detect_changepoints(close)
        regime_result = fit_regime_model(df)

        # Collect signals
        signals: list[Signal] = []
        signals.append(kst_crossover_signal(kst, kst_signal))
        signals.append(hmm_regime_signal(regime_result))
        signals.append(sma_cross_signal(sma_cross))
        signals.append(zscore_signal(zscore))

        # Aggregate
        composite_signal, confidence = aggregate_signals(signals)

        # Determine regime label
        regime_label = regime_result.regime_label

        # Check for recent structural shift
        recent_cps = [
            cp for cp in changepoints
            if (pd.Timestamp(date.today()) - pd.Timestamp(cp.date)).days <= RECENT_WINDOW * 1.5
        ]
        if recent_cps and regime_label in ("BULL", "BEAR"):
            regime_label = "SHIFT↑" if composite_signal == "BUY" else "SHIFT↓"

        # Key factors summary
        factors = []
        kst_dir = "▲" if kst.iloc[-1] > kst_signal.iloc[-1] else "▼"
        factors.append(f"KST{kst_dir}")
        factors.append(f"HMM:{regime_result.regime_label[:4]}")
        if sma_cross.iloc[-1] > 0:
            factors.append("SMA:Golden")
        elif sma_cross.iloc[-1] < 0:
            factors.append("SMA:Death")
        z_val = zscore.iloc[-1]
        if abs(z_val) > 1.5:
            factors.append(f"Z:{z_val:.1f}")
        if recent_cps:
            factors.append(f"CPD:break")

        rank_str = f"{mom_ranks[ticker]}/{len(tickers)}"

        report = MomoShiftReport(
            ticker=ticker,
            regime=regime_label,
            momentum=roc.iloc[-1],
            momentum_rank=rank_str,
            signal=composite_signal,
            confidence=round(confidence, 2),
            key_factors=" ".join(factors),
            changepoints=recent_cps,
            signals=signals,
        )
        reports.append(report)

    # Forecasting (optional)
    if forecast:
        reports = _add_forecasts(reports, ticker_dfs)

    return reports


def _add_forecasts(
    reports: list[MomoShiftReport],
    ticker_dfs: dict[str, pd.DataFrame],
) -> list[MomoShiftReport]:
    """Lazily import and run forecasting, returning updated reports."""
    from canary.forecasting.foundation import forecast_chronos

    updated = []
    for report in reports:
        close = ticker_dfs[report.ticker]["Close"]
        try:
            fc = forecast_chronos(close)
        except ImportError:
            import typer
            typer.echo(
                "Warning: forecasting extras not installed. "
                "Install with: uv pip install canary[forecast]",
                err=True,
            )
            return reports
        updated.append(MomoShiftReport(
            ticker=report.ticker,
            regime=report.regime,
            momentum=report.momentum,
            momentum_rank=report.momentum_rank,
            signal=report.signal,
            confidence=report.confidence,
            key_factors=report.key_factors,
            changepoints=report.changepoints,
            signals=report.signals,
            forecast=fc,
        ))
    return updated
