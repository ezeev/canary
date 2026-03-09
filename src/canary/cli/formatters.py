"""Rich table + JSON output formatters for MomoShiftReport and BacktestResult."""

from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING

from rich.console import Console
from rich.table import Table

if TYPE_CHECKING:
    from canary.strategy.backtest import BacktestResult
    from canary.strategy.signals import MomoShiftReport


def format_table(reports: list[MomoShiftReport]) -> None:
    """Render reports as a Rich table directly to terminal."""
    console = Console(width=100)
    table = Table(
        title=f"Canary MomoShift Report · {date.today().isoformat()}",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Ticker", style="bold")
    table.add_column("Regime")
    table.add_column("Momentum", justify="right")
    table.add_column("MomoRank", justify="center")
    table.add_column("Signal")
    table.add_column("Conf.", justify="right")
    table.add_column("Key Factors")

    signal_styles = {"BUY": "green", "SELL": "red", "HOLD": "yellow"}

    for r in reports:
        signal_style = signal_styles.get(r.signal, "")
        table.add_row(
            r.ticker,
            r.regime,
            f"{r.momentum:+.1f}%",
            r.momentum_rank,
            f"[{signal_style}]{r.signal}[/{signal_style}]",
            f"{r.confidence:.2f}",
            r.key_factors,
        )
    console.print(table)

    # Structural shifts section
    shifts = [r for r in reports if r.changepoints]
    if shifts:
        console.print("\n[bold]Structural Shifts Detected:[/bold]")
        for r in shifts:
            for cp in r.changepoints:
                console.print(f"  {r.ticker}: Change point at {cp.date} ({cp.description})")

    # Recent changepoints section
    console.print(f"\n[bold]Recent Changepoints (last 63 trading days):[/bold]")
    for r in reports:
        if r.changepoints:
            cp_str = ", ".join(f"{cp.date} ({cp.kind})" for cp in r.changepoints)
            console.print(f"  {r.ticker}: {cp_str}")
        else:
            console.print(f"  {r.ticker}: none")

    # Forecast section
    forecasted = [r for r in reports if r.forecast]
    if forecasted:
        console.print(f"\n[bold]Chronos-2 Forecast ({forecasted[0].forecast['horizon']}-day horizon):[/bold]")
        fc_table = Table(show_header=True, header_style="bold cyan")
        fc_table.add_column("Ticker", style="bold")
        fc_table.add_column("Current", justify="right")
        fc_table.add_column("P10 (bear)", justify="right")
        fc_table.add_column("P50 (base)", justify="right")
        fc_table.add_column("P90 (bull)", justify="right")
        fc_table.add_column("Expected", justify="right")

        for r in forecasted:
            fc = r.forecast
            current = fc.get("current", 0)
            p10_end = fc["p10"][-1]
            p50_end = fc["p50"][-1]
            p90_end = fc["p90"][-1]

            if current > 0:
                p10_chg = (p10_end / current - 1) * 100
                p50_chg = (p50_end / current - 1) * 100
                p90_chg = (p90_end / current - 1) * 100
                fc_table.add_row(
                    r.ticker,
                    f"${current:,.2f}",
                    f"[red]{p10_chg:+.1f}%[/red]",
                    f"{p50_chg:+.1f}%",
                    f"[green]{p90_chg:+.1f}%[/green]",
                    f"${p50_end:,.2f}",
                )
            else:
                fc_table.add_row(
                    r.ticker,
                    "—",
                    f"${p10_end:,.2f}",
                    f"${p50_end:,.2f}",
                    f"${p90_end:,.2f}",
                    f"${p50_end:,.2f}",
                )

        console.print(fc_table)

    return


def format_json(reports: list[MomoShiftReport]) -> str:
    """Serialize reports to JSON."""
    data = []
    for r in reports:
        data.append({
            "ticker": r.ticker,
            "regime": r.regime,
            "momentum": r.momentum,
            "momentum_rank": r.momentum_rank,
            "signal": r.signal,
            "confidence": r.confidence,
            "key_factors": r.key_factors,
            "changepoints": [
                {"date": cp.date, "kind": cp.kind, "description": cp.description}
                for cp in r.changepoints
            ],
            "forecast": r.forecast,
        })
    return json.dumps({"date": date.today().isoformat(), "reports": data}, indent=2)


def _color_pct(value: float, fmt: str = "+.1f") -> str:
    """Format a percentage with green/red coloring."""
    color = "green" if value >= 0 else "red"
    return f"[{color}]{value:{fmt}}%[/{color}]"


def format_backtest_table(result: BacktestResult, *, show_trades: bool = False) -> None:
    """Render backtest results as Rich tables."""
    console = Console(width=100)

    # Summary table
    summary = Table(
        title=f"Canary Backtest Report · {result.start_date} → {result.end_date}",
        show_header=True,
        header_style="bold cyan",
    )
    summary.add_column("Metric", style="bold")
    summary.add_column("Strategy", justify="right")
    summary.add_column("Buy & Hold", justify="right")

    summary.add_row("Total Return", _color_pct(result.total_return), _color_pct(result.buy_hold_return))
    summary.add_row("Annualized Return", _color_pct(result.annualized_return), "—")
    summary.add_row("Max Drawdown", _color_pct(result.max_drawdown), "—")
    summary.add_row("Sharpe Ratio", f"{result.sharpe_ratio:.2f}", "—")
    summary.add_row("Total Trades", str(result.num_trades), "—")
    summary.add_row("Win Rate", f"{result.win_rate * 100:.1f}%", "—")
    if result.cost_bps > 0:
        summary.add_row("Transaction Costs", f"{result.cost_bps:.0f} bps", "—")
    console.print(summary)

    # Per-ticker breakdown (if multiple tickers)
    if len(result.ticker_results) > 1:
        console.print()
        ticker_table = Table(
            title="Per-Ticker Breakdown",
            show_header=True,
            header_style="bold cyan",
        )
        ticker_table.add_column("Ticker", style="bold")
        ticker_table.add_column("Return", justify="right")
        ticker_table.add_column("Max DD", justify="right")
        ticker_table.add_column("Trades", justify="right")
        ticker_table.add_column("Win Rate", justify="right")
        ticker_table.add_column("vs B&H", justify="right")

        for tr in result.ticker_results:
            vs_bh = tr.total_return - tr.buy_hold_return
            ticker_table.add_row(
                tr.ticker,
                _color_pct(tr.total_return),
                _color_pct(tr.max_drawdown),
                str(tr.num_trades),
                f"{tr.win_rate * 100:.1f}%",
                _color_pct(vs_bh),
            )
        console.print(ticker_table)

    # Trade log (if requested)
    if show_trades:
        all_trades = []
        for tr in result.ticker_results:
            all_trades.extend(tr.trades)

        if all_trades:
            console.print()
            trade_table = Table(
                title="Trade Log",
                show_header=True,
                header_style="bold cyan",
            )
            trade_table.add_column("Ticker", style="bold")
            trade_table.add_column("Entry")
            trade_table.add_column("Exit")
            trade_table.add_column("Entry$", justify="right")
            trade_table.add_column("Exit$", justify="right")
            trade_table.add_column("Return%", justify="right")
            trade_table.add_column("Days", justify="right")

            for t in sorted(all_trades, key=lambda x: x.entry_date):
                trade_table.add_row(
                    t.ticker,
                    t.entry_date,
                    t.exit_date,
                    f"${t.entry_price:,.2f}",
                    f"${t.exit_price:,.2f}",
                    _color_pct(t.return_pct),
                    str(t.holding_days),
                )
            console.print(trade_table)


def format_backtest_json(result: BacktestResult) -> str:
    """Serialize backtest result to JSON."""
    data = {
        "start_date": result.start_date,
        "end_date": result.end_date,
        "tickers": result.tickers,
        "total_return": result.total_return,
        "annualized_return": result.annualized_return,
        "max_drawdown": result.max_drawdown,
        "sharpe_ratio": result.sharpe_ratio,
        "num_trades": result.num_trades,
        "win_rate": result.win_rate,
        "buy_hold_return": result.buy_hold_return,
        "cost_bps": result.cost_bps,
        "ticker_results": [
            {
                "ticker": tr.ticker,
                "total_return": tr.total_return,
                "annualized_return": tr.annualized_return,
                "max_drawdown": tr.max_drawdown,
                "num_trades": tr.num_trades,
                "win_rate": tr.win_rate,
                "buy_hold_return": tr.buy_hold_return,
                "trades": [
                    {
                        "entry_date": t.entry_date,
                        "exit_date": t.exit_date,
                        "entry_price": t.entry_price,
                        "exit_price": t.exit_price,
                        "return_pct": t.return_pct,
                        "holding_days": t.holding_days,
                    }
                    for t in tr.trades
                ],
            }
            for tr in result.ticker_results
        ],
        "equity_curve": result.equity_curve,
    }
    return json.dumps(data, indent=2)
