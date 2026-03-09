"""Pydantic-settings config: ~/.canary.toml → env vars → CLI flags."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict

from canary.config.defaults import (
    CPD_MIN_SIZE,
    CPD_MODEL,
    CPD_PENALTY,
    DEFAULT_LOOKBACK,
    FORECAST_HORIZON,
    HMM_N_REGIMES,
    SMA_FAST,
    SMA_SLOW,
    ZSCORE_WINDOW,
)

TOML_PATH = Path.home() / ".canary.toml"


class CanarySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CANARY_",
        toml_file=str(TOML_PATH) if TOML_PATH.exists() else None,
    )

    lookback: int = DEFAULT_LOOKBACK
    sma_fast: int = SMA_FAST
    sma_slow: int = SMA_SLOW
    zscore_window: int = ZSCORE_WINDOW
    hmm_n_regimes: int = HMM_N_REGIMES
    cpd_model: str = CPD_MODEL
    cpd_min_size: int = CPD_MIN_SIZE
    cpd_penalty: float = CPD_PENALTY
    forecast_horizon: int = FORECAST_HORIZON


def get_settings(**overrides: Any) -> CanarySettings:
    """Load settings with optional overrides from CLI flags."""
    return CanarySettings(**{k: v for k, v in overrides.items() if v is not None})
