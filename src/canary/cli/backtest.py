"""backtest command — thin CLI layer that delegates to the backtest pipeline."""

from typing import Annotated

import typer

from canary.config.defaults import BACKTEST_COST_BPS, BACKTEST_DEFAULT_PERIOD


def backtest(
    tickers: Annotated[
        str,
        typer.Argument(help="Comma-separated ticker symbols (e.g. SPY,QQQ,GLD)"),
    ],
    period: Annotated[
        int,
        typer.Option("--period", "-p", help="Backtest period in trading days"),
    ] = BACKTEST_DEFAULT_PERIOD,
    cost: Annotated[
        float,
        typer.Option("--cost", help="Transaction cost in basis points"),
    ] = BACKTEST_COST_BPS,
    weights: Annotated[
        str | None,
        typer.Option("--weights", "-w", help="Comma-separated weights (e.g. 0.4,0.3,0.3)"),
    ] = None,
    output: Annotated[
        str,
        typer.Option("--output", "-o", help="Output format: table or json"),
    ] = "table",
    trades: Annotated[
        bool,
        typer.Option("--trades", help="Show individual trade log"),
    ] = False,
) -> None:
    """Backtest momoshift signals over historical data."""
    ticker_list = [t.strip().upper() for t in tickers.split(",") if t.strip()]
    if not ticker_list:
        typer.echo("Error: provide at least one ticker.", err=True)
        raise typer.Exit(code=2)

    weight_list: list[float] | None = None
    if weights:
        weight_list = [float(w.strip()) for w in weights.split(",")]
        if len(weight_list) != len(ticker_list):
            typer.echo("Error: number of weights must match number of tickers.", err=True)
            raise typer.Exit(code=2)

    from canary.pipeline.backtest import run_backtest

    result = run_backtest(
        tickers=ticker_list,
        period=period,
        cost_bps=cost,
        weights=weight_list,
    )

    from canary.cli.formatters import format_backtest_json, format_backtest_table

    if output == "json":
        typer.echo(format_backtest_json(result))
    else:
        format_backtest_table(result, show_trades=trades)
