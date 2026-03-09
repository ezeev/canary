"""momoshift command — thin CLI layer that delegates to the pipeline."""

from typing import Annotated

import typer

from canary.pipeline.momoshift import run_momoshift


def momoshift(
    tickers: Annotated[
        str,
        typer.Argument(help="Comma-separated ticker symbols (e.g. SPY,QQQ,GLD)"),
    ],
    lookback: Annotated[
        int,
        typer.Option("--lookback", "-l", help="Lookback period in trading days"),
    ] = 252,
    output: Annotated[
        str,
        typer.Option("--output", "-o", help="Output format: table or json"),
    ] = "table",
    forecast: Annotated[
        bool,
        typer.Option("--forecast", "-f", help="Include neural forecasting (requires [forecast] extras)"),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option("--quiet", "-q", help="Suppress output; exit code only (0=no shift, 1=shift)"),
    ] = False,
) -> None:
    """Analyze momentum shifts for the given tickers."""
    ticker_list = [t.strip().upper() for t in tickers.split(",") if t.strip()]
    if not ticker_list:
        typer.echo("Error: provide at least one ticker.", err=True)
        raise typer.Exit(code=2)

    reports = run_momoshift(
        tickers=ticker_list,
        lookback=lookback,
        forecast=forecast,
    )

    if quiet:
        has_shift = any(r.signal in ("BUY", "SELL") for r in reports)
        raise typer.Exit(code=1 if has_shift else 0)

    from canary.cli.formatters import format_json, format_table

    if output == "json":
        typer.echo(format_json(reports))
    else:
        format_table(reports)
