"""Tests for signal aggregation."""

from canary.strategy.signals import Signal, aggregate_signals


def test_aggregate_all_bullish():
    signals = [
        Signal("A", "bullish", 0.8),
        Signal("B", "bullish", 0.7),
    ]
    action, conf = aggregate_signals(signals)
    assert action == "BUY"
    assert conf >= 0.6


def test_aggregate_all_bearish():
    signals = [
        Signal("A", "bearish", 0.8),
        Signal("B", "bearish", 0.7),
    ]
    action, conf = aggregate_signals(signals)
    assert action == "SELL"
    assert conf >= 0.6


def test_aggregate_mixed():
    signals = [
        Signal("A", "bullish", 0.5),
        Signal("B", "bearish", 0.5),
    ]
    action, conf = aggregate_signals(signals)
    assert action == "HOLD"


def test_aggregate_empty():
    action, conf = aggregate_signals([])
    assert action == "HOLD"
    assert conf == 0.5
