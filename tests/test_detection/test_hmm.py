"""Tests for HMM regime detection."""

from canary.detection.hmm import fit_regime_model
from canary.strategy.signals import RegimeResult
from tests.conftest import make_synthetic_ohlcv


def test_fit_regime_model():
    df = make_synthetic_ohlcv(days=504)
    result = fit_regime_model(df)
    assert isinstance(result, RegimeResult)
    assert result.regime_label in ("BULL", "BEAR")
    assert 0 <= result.transition_prob <= 1
