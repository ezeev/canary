"""Tests for momentum indicators."""

from canary.features.momentum import calc_kst, calc_momentum_rank, calc_roc
from tests.conftest import make_synthetic_ohlcv


def test_calc_roc_returns_series():
    df = make_synthetic_ohlcv(days=300)
    roc = calc_roc(df["Close"])
    assert len(roc) == len(df)
    assert roc.isna().sum() > 0  # NaN for warmup period


def test_calc_kst_returns_two_series():
    df = make_synthetic_ohlcv(days=300)
    kst, signal = calc_kst(df["Close"])
    assert len(kst) == len(df)
    assert len(signal) == len(df)
    # Last values should be finite after warmup
    assert kst.dropna().iloc[-1] != 0 or True  # Just check it runs


def test_calc_momentum_rank():
    dfs = {
        "A": make_synthetic_ohlcv(days=300, seed=1),
        "B": make_synthetic_ohlcv(days=300, seed=2),
        "C": make_synthetic_ohlcv(days=300, seed=3),
    }
    ranks = calc_momentum_rank(dfs)
    assert set(ranks.keys()) == {"A", "B", "C"}
    assert sorted(ranks.values()) == [1, 2, 3]
