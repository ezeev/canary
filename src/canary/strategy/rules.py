"""Individual signal rules — each returns a Signal."""

from __future__ import annotations

import pandas as pd

from canary.strategy.signals import RegimeResult, Signal


def kst_crossover_signal(kst: pd.Series, kst_signal: pd.Series, *, at: int = -1) -> Signal:
    """Bullish when KST > signal line, bearish when below."""
    diff = kst.iloc[at] - kst_signal.iloc[at]
    if diff > 0:
        return Signal(name="KST", direction="bullish", strength=min(abs(diff) * 100, 1.0))
    elif diff < 0:
        return Signal(name="KST", direction="bearish", strength=min(abs(diff) * 100, 1.0))
    return Signal(name="KST", direction="neutral", strength=0.0)


def hmm_regime_signal(regime: RegimeResult) -> Signal:
    """Signal based on HMM regime classification."""
    if regime.regime_label == "BULL":
        return Signal(
            name="HMM",
            direction="bullish",
            strength=regime.transition_prob,
        )
    else:
        return Signal(
            name="HMM",
            direction="bearish",
            strength=regime.transition_prob,
        )


def sma_cross_signal(sma_cross: pd.Series, *, at: int = -1) -> Signal:
    """Bullish on golden cross, bearish on death cross."""
    val = sma_cross.iloc[at]
    if val > 0:
        return Signal(name="SMA", direction="bullish", strength=0.7)
    elif val < 0:
        return Signal(name="SMA", direction="bearish", strength=0.7)
    return Signal(name="SMA", direction="neutral", strength=0.0)


def zscore_signal(zscore: pd.Series, *, at: int = -1) -> Signal:
    """Contrarian signal: extreme z-scores suggest mean reversion."""
    z = zscore.iloc[at]
    if z < -1.5:
        return Signal(name="Z-Score", direction="bullish", strength=min(abs(z) / 3, 1.0))
    elif z > 1.5:
        return Signal(name="Z-Score", direction="bearish", strength=min(abs(z) / 3, 1.0))
    return Signal(name="Z-Score", direction="neutral", strength=0.0)
