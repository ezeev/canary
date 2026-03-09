"""Backtest pipeline — replay momoshift signals over historical data."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

from canary.config.defaults import (
    BACKTEST_COST_BPS,
    BACKTEST_DEFAULT_PERIOD,
    BACKTEST_HMM_WINDOW,
    BACKTEST_REFIT_INTERVAL,
)
from canary.data.providers import DataProvider, YFinanceProvider
from canary.strategy.backtest import (
    BacktestResult,
    TickerBacktestResult,
    TradeRecord,
)


def run_backtest(
    tickers: list[str],
    period: int = BACKTEST_DEFAULT_PERIOD,
    cost_bps: float = BACKTEST_COST_BPS,
    weights: list[float] | None = None,
    refit_interval: int = BACKTEST_REFIT_INTERVAL,
    hmm_window: int = BACKTEST_HMM_WINDOW,
    provider: DataProvider | None = None,
) -> BacktestResult:
    """Run a walk-forward backtest using momoshift signal logic."""
    if provider is None:
        provider = YFinanceProvider()

    if weights is None:
        weights = [1.0 / len(tickers)] * len(tickers)

    end = date.today()
    # Extra buffer for indicator warmup (SMA 200 + KST ~55 periods)
    warmup = 300
    start = end - timedelta(days=int((period + warmup) * 1.8))

    ticker_dfs: dict[str, pd.DataFrame] = {}
    for ticker in tickers:
        ticker_dfs[ticker] = provider.fetch(ticker, start, end)

    # Per-ticker simulation
    ticker_results: list[TickerBacktestResult] = []
    ticker_equity_curves: list[pd.Series] = []

    for ticker in tickers:
        df = ticker_dfs[ticker]
        result, equity = _simulate_ticker(
            ticker, df, period, cost_bps, refit_interval, hmm_window
        )
        ticker_results.append(result)
        ticker_equity_curves.append(equity)

    # Portfolio aggregation: weighted sum of equity curves
    portfolio_equity = _aggregate_equity_curves(ticker_equity_curves, weights)
    portfolio_metrics = _calc_metrics(portfolio_equity)

    total_trades = sum(r.num_trades for r in ticker_results)
    winning_trades = sum(
        sum(1 for t in r.trades if t.return_pct > 0) for r in ticker_results
    )
    overall_win_rate = winning_trades / total_trades if total_trades > 0 else 0.0

    # Buy-and-hold portfolio
    bh_returns = [r.buy_hold_return for r in ticker_results]
    portfolio_bh = sum(w * r for w, r in zip(weights, bh_returns))

    # Equity curve as dict
    eq_dict = {
        d.strftime("%Y-%m-%d"): round(v, 6)
        for d, v in zip(portfolio_equity.index, portfolio_equity.values)
    }

    return BacktestResult(
        start_date=portfolio_equity.index[0].strftime("%Y-%m-%d"),
        end_date=portfolio_equity.index[-1].strftime("%Y-%m-%d"),
        tickers=tickers,
        total_return=portfolio_metrics["total_return"],
        annualized_return=portfolio_metrics["annualized_return"],
        max_drawdown=portfolio_metrics["max_drawdown"],
        sharpe_ratio=portfolio_metrics["sharpe_ratio"],
        num_trades=total_trades,
        win_rate=overall_win_rate,
        buy_hold_return=portfolio_bh,
        cost_bps=cost_bps,
        ticker_results=ticker_results,
        equity_curve=eq_dict,
    )


def _simulate_ticker(
    ticker: str,
    df: pd.DataFrame,
    period: int,
    cost_bps: float,
    refit_interval: int,
    hmm_window: int,
) -> tuple[TickerBacktestResult, pd.Series]:
    """Walk-forward simulation for a single ticker."""
    from canary.detection.hmm import fit_regime_model
    from canary.features.momentum import calc_kst
    from canary.features.regime import calc_sma_cross, calc_zscore
    from canary.strategy.rules import (
        hmm_regime_signal,
        kst_crossover_signal,
        sma_cross_signal,
        zscore_signal,
    )
    from canary.strategy.signals import Signal, aggregate_signals

    close = df["Close"]

    # Pre-compute causal features on full data (single pass)
    kst, kst_sig = calc_kst(close)
    sma_cross = calc_sma_cross(close)
    zscore = calc_zscore(close)

    # Determine eval_start: first index where all features are valid
    all_features = pd.concat([kst, kst_sig, sma_cross, zscore], axis=1)
    valid_mask = all_features.notna().all(axis=1)
    first_valid = valid_mask.idxmax() if valid_mask.any() else None

    if first_valid is None:
        # No valid data — return empty result
        return _empty_ticker_result(ticker), pd.Series(dtype=float)

    first_valid_pos = df.index.get_loc(first_valid)

    # Use the last `period` bars for evaluation, but not before first_valid
    eval_start = max(first_valid_pos, len(df) - period)
    eval_end = len(df)

    # State
    cost_mult = cost_bps / 10_000
    in_position = False
    entry_price = 0.0
    entry_date = ""
    equity = 1.0
    trades: list[TradeRecord] = []
    equity_values: list[float] = []
    equity_dates: list = []

    # HMM regime cache
    regime_result = None
    steps_since_refit = refit_interval  # force refit on first step

    for t in range(eval_start, eval_end):
        current_close = close.iloc[t]
        current_date = df.index[t]

        # Re-fit HMM periodically
        steps_since_refit += 1
        if steps_since_refit >= refit_interval:
            hmm_start = max(0, t - hmm_window)
            hmm_df = df.iloc[hmm_start : t + 1]
            if len(hmm_df) >= 50:
                try:
                    regime_result = fit_regime_model(hmm_df)
                except Exception:
                    pass  # keep previous regime_result
            steps_since_refit = 0

        # Evaluate signals at position t
        signals: list[Signal] = []
        signals.append(kst_crossover_signal(kst, kst_sig, at=t))
        if regime_result is not None:
            signals.append(hmm_regime_signal(regime_result))
        signals.append(sma_cross_signal(sma_cross, at=t))
        signals.append(zscore_signal(zscore, at=t))

        action, _confidence = aggregate_signals(signals)

        # Execute trades
        if action == "BUY" and not in_position:
            entry_price = current_close * (1 + cost_mult)  # slippage on entry
            entry_date = current_date.strftime("%Y-%m-%d")
            in_position = True
        elif action == "SELL" and in_position:
            exit_price = current_close * (1 - cost_mult)  # slippage on exit
            ret = (exit_price / entry_price) - 1
            equity *= 1 + ret
            trades.append(
                TradeRecord(
                    ticker=ticker,
                    entry_date=entry_date,
                    exit_date=current_date.strftime("%Y-%m-%d"),
                    entry_price=round(entry_price, 2),
                    exit_price=round(exit_price, 2),
                    return_pct=round(ret * 100, 2),
                    holding_days=(current_date - pd.Timestamp(entry_date)).days,
                )
            )
            in_position = False

        # Track equity (mark-to-market if in position)
        if in_position:
            unrealized = (current_close / entry_price) - 1
            equity_values.append(equity * (1 + unrealized))
        else:
            equity_values.append(equity)
        equity_dates.append(current_date)

    # Close any open position at end
    if in_position and len(df) > 0:
        final_close = close.iloc[-1] * (1 - cost_mult)
        ret = (final_close / entry_price) - 1
        equity *= 1 + ret
        trades.append(
            TradeRecord(
                ticker=ticker,
                entry_date=entry_date,
                exit_date=df.index[-1].strftime("%Y-%m-%d"),
                entry_price=round(entry_price, 2),
                exit_price=round(final_close, 2),
                return_pct=round(ret * 100, 2),
                holding_days=(df.index[-1] - pd.Timestamp(entry_date)).days,
            )
        )
        equity_values[-1] = equity

    equity_series = pd.Series(equity_values, index=equity_dates)

    # Buy-and-hold return
    bh_return = (close.iloc[-1] / close.iloc[eval_start]) - 1

    # Metrics
    metrics = _calc_metrics(equity_series)
    winning = sum(1 for t in trades if t.return_pct > 0)
    win_rate = winning / len(trades) if trades else 0.0

    result = TickerBacktestResult(
        ticker=ticker,
        total_return=metrics["total_return"],
        annualized_return=metrics["annualized_return"],
        max_drawdown=metrics["max_drawdown"],
        num_trades=len(trades),
        win_rate=win_rate,
        buy_hold_return=round(bh_return * 100, 2),
        trades=trades,
    )
    return result, equity_series


def _aggregate_equity_curves(
    curves: list[pd.Series], weights: list[float]
) -> pd.Series:
    """Weighted sum of equity curves, normalized to start at 1.0."""
    if not curves or all(c.empty for c in curves):
        return pd.Series(dtype=float)

    # Align all curves to common dates
    combined = pd.DataFrame({i: c for i, c in enumerate(curves)})
    combined = combined.ffill().bfill()

    # Normalize each to start at 1.0
    for col in combined.columns:
        first_val = combined[col].iloc[0]
        if first_val != 0:
            combined[col] = combined[col] / first_val

    # Weighted sum
    portfolio = sum(w * combined[i] for i, w in enumerate(weights))
    return portfolio


def _calc_metrics(equity: pd.Series) -> dict:
    """Calculate performance metrics from an equity curve."""
    if equity.empty or len(equity) < 2:
        return {
            "total_return": 0.0,
            "annualized_return": 0.0,
            "max_drawdown": 0.0,
            "sharpe_ratio": 0.0,
        }

    total_return = (equity.iloc[-1] / equity.iloc[0]) - 1

    # Annualized return (252 trading days/year)
    n_days = len(equity)
    years = n_days / 252
    if years > 0 and (1 + total_return) > 0:
        ann_return = (1 + total_return) ** (1 / years) - 1
    else:
        ann_return = 0.0

    # Max drawdown
    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax
    max_dd = drawdown.min()

    # Sharpe ratio (annualized, assuming risk-free = 0)
    daily_returns = equity.pct_change().dropna()
    if len(daily_returns) > 1 and daily_returns.std() > 0:
        sharpe = (daily_returns.mean() / daily_returns.std()) * np.sqrt(252)
    else:
        sharpe = 0.0

    return {
        "total_return": round(total_return * 100, 2),
        "annualized_return": round(ann_return * 100, 2),
        "max_drawdown": round(max_dd * 100, 2),
        "sharpe_ratio": round(sharpe, 2),
    }


def _empty_ticker_result(ticker: str) -> TickerBacktestResult:
    return TickerBacktestResult(
        ticker=ticker,
        total_return=0.0,
        annualized_return=0.0,
        max_drawdown=0.0,
        num_trades=0,
        win_rate=0.0,
        buy_hold_return=0.0,
    )
