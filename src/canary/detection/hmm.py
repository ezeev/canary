"""Hidden Markov Model regime detection using hmmlearn."""

from __future__ import annotations

import warnings

import numpy as np
from hmmlearn.hmm import GaussianHMM

from canary.config.defaults import HMM_COVARIANCE_TYPE, HMM_N_REGIMES
from canary.strategy.signals import RegimeResult


def fit_regime_model(
    df: "pd.DataFrame",
    n_regimes: int = HMM_N_REGIMES,
) -> RegimeResult:
    """Fit a Gaussian HMM to returns + volatility and classify current regime."""
    close = df["Close"]
    returns = close.pct_change().dropna()
    vol = returns.rolling(window=21).std().dropna()

    # Align series
    common_idx = returns.index.intersection(vol.index)
    features = np.column_stack([
        returns.loc[common_idx].values,
        vol.loc[common_idx].values,
    ])

    # Fit HMM (suppress convergence and numpy warnings from hmmlearn)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = GaussianHMM(
            n_components=n_regimes,
            covariance_type=HMM_COVARIANCE_TYPE,
            n_iter=100,
            random_state=42,
        )
        model.fit(features)

        states = model.predict(features)
        current_state = states[-1]

        # Label regimes by mean return: higher mean = BULL
        # Guard against degenerate case where HMM assigns all points to one regime
        regime_means = []
        for i in range(n_regimes):
            mask = states == i
            regime_means.append(features[mask, 0].mean() if mask.any() else -np.inf)
        bull_regime = int(np.argmax(regime_means))

    if current_state == bull_regime:
        label = "BULL"
    else:
        label = "BEAR"

    # Transition probability from current state
    trans_prob = model.transmat_[current_state, current_state]

    return RegimeResult(
        current_regime=current_state,
        regime_label=label,
        transition_prob=float(trans_prob),
    )
