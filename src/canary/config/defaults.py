"""Default parameter constants for the canary pipeline."""

# Momentum
ROC_PERIODS = [1, 3, 6, 12]  # months (approx trading days)
ROC_PERIODS_DAYS = [21, 63, 126, 252]

# KST Oscillator
KST_ROC_PERIODS = [10, 15, 20, 30]
KST_SMA_PERIODS = [10, 10, 10, 15]
KST_SIGNAL_PERIOD = 9

# SMA Cross
SMA_FAST = 50
SMA_SLOW = 200

# Z-Score
ZSCORE_WINDOW = 63  # ~3 months

# OBV — no special params needed

# HMM
HMM_N_REGIMES = 2
HMM_COVARIANCE_TYPE = "full"

# Changepoint detection
CPD_MODEL = "rbf"
CPD_MIN_SIZE = 21  # ~1 month
CPD_PENALTY = 10.0

# Lookback
DEFAULT_LOOKBACK = 252  # ~1 year
RECENT_WINDOW = 63  # ~3 months for "recent" changepoints

# Forecasting
FORECAST_HORIZON = 21  # ~1 month ahead

# Backtesting
BACKTEST_REFIT_INTERVAL = 21  # re-fit HMM/CPD monthly
BACKTEST_HMM_WINDOW = 504  # 2-year rolling window for HMM
BACKTEST_DEFAULT_PERIOD = 756  # ~3 years
BACKTEST_COST_BPS = 0  # no transaction costs by default
