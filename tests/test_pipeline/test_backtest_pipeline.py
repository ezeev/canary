"""Integration tests for the backtest pipeline using MockProvider."""

import pytest

from tests.conftest import MockProvider, make_synthetic_ohlcv

from canary.pipeline.backtest import run_backtest


@pytest.fixture
def backtest_provider() -> MockProvider:
    """Provider with enough data for backtesting (756 + warmup)."""
    provider = MockProvider()
    for ticker in ["SPY", "QQQ", "GLD"]:
        provider.add(ticker, make_synthetic_ohlcv(days=1200, seed=hash(ticker) % 2**31))
    return provider


def test_single_ticker_backtest(backtest_provider):
    result = run_backtest(
        tickers=["SPY"],
        period=504,
        provider=backtest_provider,
        refit_interval=63,  # less frequent to speed up test
    )
    assert result.tickers == ["SPY"]
    assert len(result.ticker_results) == 1
    assert len(result.equity_curve) > 0
    assert result.start_date < result.end_date
    assert result.num_trades == result.ticker_results[0].num_trades


def test_multi_ticker_backtest(backtest_provider):
    result = run_backtest(
        tickers=["SPY", "QQQ"],
        period=504,
        provider=backtest_provider,
        refit_interval=63,
    )
    assert len(result.ticker_results) == 2
    assert result.tickers == ["SPY", "QQQ"]
    # Portfolio metrics should exist
    assert isinstance(result.sharpe_ratio, float)
    assert isinstance(result.max_drawdown, float)


def test_custom_weights(backtest_provider):
    result = run_backtest(
        tickers=["SPY", "QQQ"],
        period=504,
        weights=[0.7, 0.3],
        provider=backtest_provider,
        refit_interval=63,
    )
    assert len(result.ticker_results) == 2


def test_with_transaction_costs(backtest_provider):
    result_no_cost = run_backtest(
        tickers=["SPY"],
        period=504,
        cost_bps=0,
        provider=backtest_provider,
        refit_interval=63,
    )
    result_with_cost = run_backtest(
        tickers=["SPY"],
        period=504,
        cost_bps=50,
        provider=backtest_provider,
        refit_interval=63,
    )
    # With costs, return should be lower (assuming same trades)
    assert result_with_cost.cost_bps == 50
    if result_no_cost.num_trades > 0:
        assert result_with_cost.total_return <= result_no_cost.total_return


def test_equity_curve_length(backtest_provider):
    result = run_backtest(
        tickers=["SPY"],
        period=504,
        provider=backtest_provider,
        refit_interval=63,
    )
    # Equity curve should have roughly `period` entries
    assert len(result.equity_curve) > 100
    # Values should be positive
    assert all(v > 0 for v in result.equity_curve.values())


def test_buy_hold_return_reasonable(backtest_provider):
    result = run_backtest(
        tickers=["SPY"],
        period=504,
        provider=backtest_provider,
        refit_interval=63,
    )
    tr = result.ticker_results[0]
    # Buy-and-hold should be a finite number
    assert -100 < tr.buy_hold_return < 500


def test_strategy_differs_from_buy_hold(backtest_provider):
    """Signals should produce different returns than pure buy-and-hold."""
    result = run_backtest(
        tickers=["SPY"],
        period=504,
        provider=backtest_provider,
        refit_interval=63,
    )
    tr = result.ticker_results[0]
    # If there were trades, strategy return should differ from buy-and-hold
    if tr.num_trades > 0:
        assert tr.total_return != tr.buy_hold_return
