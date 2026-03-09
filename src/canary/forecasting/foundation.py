"""Chronos-2 zero-shot forecasting wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING

from canary.config.defaults import FORECAST_HORIZON

if TYPE_CHECKING:
    import pandas as pd


def forecast_chronos(
    close: "pd.Series",
    horizon: int = FORECAST_HORIZON,
) -> dict:
    """Generate probabilistic forecast using Chronos-2.

    Returns dict with quantile forecasts (10th, 50th, 90th percentiles).
    """
    import torch
    from chronos import ChronosPipeline

    pipeline = ChronosPipeline.from_pretrained(
        "amazon/chronos-t5-small",
        device_map="auto",
        dtype=torch.float32,
    )

    context = torch.tensor(close.values, dtype=torch.float32).unsqueeze(0)
    forecast = pipeline.predict(context, horizon)

    # forecast shape: (1, num_samples, horizon)
    samples = forecast.squeeze(0).numpy()

    import numpy as np
    import pandas as pd

    last_date = close.index[-1]
    forecast_dates = pd.bdate_range(start=last_date + pd.Timedelta(days=1), periods=horizon)

    return {
        "horizon": horizon,
        "current": float(close.iloc[-1]),
        "dates": [d.isoformat() for d in forecast_dates],
        "p10": np.percentile(samples, 10, axis=0).tolist(),
        "p50": np.percentile(samples, 50, axis=0).tolist(),
        "p90": np.percentile(samples, 90, axis=0).tolist(),
    }
