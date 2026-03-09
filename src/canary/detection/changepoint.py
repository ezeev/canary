"""Changepoint detection using ruptures."""

from __future__ import annotations

import numpy as np
import ruptures as rpt

from canary.config.defaults import CPD_MIN_SIZE, CPD_MODEL, CPD_PENALTY
from canary.strategy.signals import ChangePointResult


def detect_changepoints(
    close: "pd.Series",
    model: str = CPD_MODEL,
    min_size: int = CPD_MIN_SIZE,
    penalty: float = CPD_PENALTY,
) -> list[ChangePointResult]:
    """Detect structural changepoints in a price series.

    Runs on both momentum (returns) and volatility (rolling std of returns).
    """
    import pandas as pd

    returns = close.pct_change().dropna()
    vol = returns.rolling(window=21).std().dropna()

    results: list[ChangePointResult] = []

    for series, kind in [(returns, "momentum"), (vol, "volatility")]:
        signal = series.values.reshape(-1, 1)
        if len(signal) < min_size * 2:
            continue

        algo = rpt.Pelt(model=model, min_size=min_size).fit(signal)
        breakpoints = algo.predict(pen=penalty)

        # ruptures returns indices (1-based), last is always len(signal)
        for bp in breakpoints[:-1]:
            if bp < len(series):
                bp_date = series.index[bp]
                if isinstance(bp_date, pd.Timestamp):
                    date_str = bp_date.strftime("%Y-%m-%d")
                else:
                    date_str = str(bp_date)

                desc = f"{kind} regime shift"
                if kind == "momentum":
                    before = np.mean(signal[max(0, bp - min_size) : bp])
                    after = np.mean(signal[bp : min(len(signal), bp + min_size)])
                    direction = "BEAR→BULL" if after > before else "BULL→BEAR"
                    desc = f"{kind} regime shift {direction}"

                results.append(ChangePointResult(
                    date=date_str,
                    kind=kind,
                    description=desc,
                ))

    return results
