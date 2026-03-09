"""Tests for individual signal rules."""

import pandas as pd

from canary.strategy.rules import (
    hmm_regime_signal,
    kst_crossover_signal,
    sma_cross_signal,
    zscore_signal,
)
from canary.strategy.signals import RegimeResult


def test_kst_crossover_bullish():
    kst = pd.Series([0.01, 0.02, 0.05])
    signal_line = pd.Series([0.03, 0.03, 0.03])
    sig = kst_crossover_signal(kst, signal_line)
    assert sig.direction == "bullish"


def test_kst_crossover_bearish():
    kst = pd.Series([0.05, 0.02, 0.01])
    signal_line = pd.Series([0.03, 0.03, 0.03])
    sig = kst_crossover_signal(kst, signal_line)
    assert sig.direction == "bearish"


def test_hmm_regime_bull():
    regime = RegimeResult(current_regime=0, regime_label="BULL", transition_prob=0.9)
    sig = hmm_regime_signal(regime)
    assert sig.direction == "bullish"


def test_sma_cross_golden():
    cross = pd.Series([0.0, 1.0, 1.0])
    sig = sma_cross_signal(cross)
    assert sig.direction == "bullish"


def test_zscore_extreme_low():
    z = pd.Series([-0.5, -1.0, -2.0])
    sig = zscore_signal(z)
    assert sig.direction == "bullish"  # contrarian


def test_zscore_neutral():
    z = pd.Series([0.0, 0.5, 0.3])
    sig = zscore_signal(z)
    assert sig.direction == "neutral"
