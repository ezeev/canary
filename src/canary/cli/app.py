"""Typer app entry point — registers all subcommands."""

import typer

from canary.cli.backtest import backtest
from canary.cli.momoshift import momoshift

app = typer.Typer(
    name="canary",
    help="Financial momentum shift detection CLI.",
    no_args_is_help=True,
    invoke_without_command=True,
)

app.command()(momoshift)
app.command(name="backtest")(backtest)


def main() -> None:
    app()
