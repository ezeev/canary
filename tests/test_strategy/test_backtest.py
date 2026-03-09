"""Tests for backtest domain objects and metrics calculation."""

from canary.strategy.backtest import BacktestResult, TickerBacktestResult, TradeRecord


def test_trade_record_construction():
    trade = TradeRecord(
        ticker="SPY",
        entry_date="2024-01-10",
        exit_date="2024-02-15",
        entry_price=470.0,
        exit_price=490.0,
        return_pct=4.26,
        holding_days=36,
    )
    assert trade.ticker == "SPY"
    assert trade.return_pct == 4.26
    assert trade.holding_days == 36


def test_ticker_result_construction():
    result = TickerBacktestResult(
        ticker="QQQ",
        total_return=15.5,
        annualized_return=12.3,
        max_drawdown=-8.2,
        num_trades=5,
        win_rate=0.6,
        buy_hold_return=10.0,
    )
    assert result.ticker == "QQQ"
    assert result.trades == []


def test_backtest_result_construction():
    result = BacktestResult(
        start_date="2023-01-01",
        end_date="2025-12-31",
        tickers=["SPY", "QQQ"],
        total_return=25.0,
        annualized_return=8.0,
        max_drawdown=-12.0,
        sharpe_ratio=0.85,
        num_trades=10,
        win_rate=0.65,
        buy_hold_return=20.0,
        cost_bps=10.0,
    )
    assert result.tickers == ["SPY", "QQQ"]
    assert result.equity_curve == {}
    assert result.ticker_results == []


def test_metrics_with_known_equity_curve():
    """Verify _calc_metrics with a predictable equity curve."""
    import pandas as pd
    from canary.pipeline.backtest import _calc_metrics

    # Equity goes 1.0 → 1.1 over 252 days (10% total, ~10% annualized)
    index = pd.bdate_range("2024-01-01", periods=252)
    values = [1.0 + 0.1 * (i / 251) for i in range(252)]
    equity = pd.Series(values, index=index)

    metrics = _calc_metrics(equity)
    assert metrics["total_return"] > 9.0  # ~10%
    assert metrics["total_return"] < 11.0
    assert metrics["annualized_return"] > 9.0
    assert metrics["max_drawdown"] >= -1.0  # monotonic, negligible drawdown


def test_metrics_with_drawdown():
    """Verify max drawdown calculation."""
    import pandas as pd
    from canary.pipeline.backtest import _calc_metrics

    index = pd.bdate_range("2024-01-01", periods=5)
    # 1.0 → 1.2 → 0.9 → 1.0 → 1.1  (drawdown from 1.2 to 0.9 = -25%)
    equity = pd.Series([1.0, 1.2, 0.9, 1.0, 1.1], index=index)

    metrics = _calc_metrics(equity)
    assert metrics["max_drawdown"] == -25.0
