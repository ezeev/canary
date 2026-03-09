"""Backtest domain objects — trade records, per-ticker and portfolio results."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TradeRecord:
    ticker: str
    entry_date: str
    exit_date: str
    entry_price: float
    exit_price: float
    return_pct: float
    holding_days: int


@dataclass(frozen=True)
class TickerBacktestResult:
    ticker: str
    total_return: float
    annualized_return: float
    max_drawdown: float
    num_trades: int
    win_rate: float
    buy_hold_return: float
    trades: list[TradeRecord] = field(default_factory=list)


@dataclass(frozen=True)
class BacktestResult:
    start_date: str
    end_date: str
    tickers: list[str]
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe_ratio: float
    num_trades: int
    win_rate: float
    buy_hold_return: float
    cost_bps: float
    ticker_results: list[TickerBacktestResult] = field(default_factory=list)
    equity_curve: dict[str, float] = field(default_factory=dict)
