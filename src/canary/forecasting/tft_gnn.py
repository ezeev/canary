"""TFT-GNN hybrid for inter-asset relational learning."""

from __future__ import annotations


def forecast_tft_gnn(
    ticker_dfs: "dict[str, pd.DataFrame]",
    horizon: int = 21,
) -> dict:
    """TFT-GNN hybrid that models inter-asset dependencies.

    Placeholder — requires graph construction and custom architecture.
    """
    raise NotImplementedError(
        "TFT-GNN forecasting is not yet implemented. "
        "Use --forecast for zero-shot Chronos-2 forecasting instead."
    )
