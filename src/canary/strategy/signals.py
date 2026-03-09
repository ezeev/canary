"""Domain objects and composite signal aggregator."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ChangePointResult:
    date: str
    kind: str  # "momentum" or "volatility"
    description: str


@dataclass(frozen=True)
class RegimeResult:
    current_regime: int  # 0 or 1
    regime_label: str  # "BULL", "BEAR", "SHIFT↑", "SHIFT↓"
    transition_prob: float


@dataclass(frozen=True)
class Signal:
    name: str
    direction: str  # "bullish", "bearish", "neutral"
    strength: float  # 0.0 to 1.0


@dataclass(frozen=True)
class MomoShiftReport:
    ticker: str
    regime: str
    momentum: float  # percentage
    momentum_rank: str  # e.g. "2/4"
    signal: str  # "BUY", "SELL", "HOLD"
    confidence: float
    key_factors: str
    changepoints: list[ChangePointResult] = field(default_factory=list)
    signals: list[Signal] = field(default_factory=list)
    forecast: dict | None = None


def aggregate_signals(signals: list[Signal]) -> tuple[str, float]:
    """Combine individual signals into a composite BUY/SELL/HOLD + confidence."""
    if not signals:
        return "HOLD", 0.5

    bullish = [s for s in signals if s.direction == "bullish"]
    bearish = [s for s in signals if s.direction == "bearish"]

    bull_score = sum(s.strength for s in bullish)
    bear_score = sum(s.strength for s in bearish)
    total = bull_score + bear_score

    if total == 0:
        return "HOLD", 0.5

    ratio = bull_score / total

    if ratio >= 0.6:
        return "BUY", ratio
    elif ratio <= 0.4:
        return "SELL", 1.0 - ratio
    else:
        return "HOLD", 0.5 + abs(ratio - 0.5)
