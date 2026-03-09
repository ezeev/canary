"""Temporal Fusion Transformer wrapper."""

from __future__ import annotations


def forecast_tft(
    df: "pd.DataFrame",
    horizon: int = 21,
) -> dict:
    """Train/load TFT model and generate forecast.

    Placeholder — requires pytorch-forecasting and significant training data.
    """
    raise NotImplementedError(
        "TFT forecasting requires training data and model setup. "
        "Use --forecast for zero-shot Chronos-2 forecasting instead."
    )
