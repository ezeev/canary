# Quantitative momentum shift model


This actionable plan outlines the steps to build a Python-based system for monitoring momentum shifts in Exchange-Traded Funds (ETFs) by integrating classical technical analysis, statistical regime detection, and advanced neural architectures.

### 1. Environment and Data Acquisition
The first step is to establish a reliable pipeline for retrieving high-quality historical data.
*   **Target Universe:** Monitor broad-market ETFs like **SPY** (S&P 500) and sector-specific ones such as **XLK** (Technology), **XLF** (Financials), and **XLE** (Energy).
*   **Python Libraries:** Install `yfinance` or the `eodhd` library to fetch daily **OHLCV** (Open, High, Low, Close, Volume) data.
*   **Data Retrieval:** Use `api.get_historical_data` (EODHD) or `yf.download` to automate the extraction of at least 15 years of data to capture multiple market regimes.

### 2. Feature Engineering: Calculating Momentum Signals
To identify momentum, you must transform raw price data into velocity and strength indicators.
*   **Basic Momentum (ROC):** Calculate the **Rate of Change** over specified periods (e.g., $n=9$ or $n=14$) using the formula: $ROC = \frac{Price_t - Price_{t-n}}{Price_{t-n}} \times 100$.
*   **Know Sure Thing (KST) Oscillator:** Implement the KST indicator to smooth noise by aggregating four different ROC timeframes (10, 15, 20, and 30 periods), each weighted to create a composite signal.
*   **Confirming Trends with Volume:** Calculate **On-Balance Volume (OBV)**; a true momentum shift is typically confirmed when price movement aligns with increasing volume.
*   **ETF-Specific Ranking:** Track **12-month returns** (12-month momentum) to identify which "trains" are moving fastest.

### 3. Detecting Structural Shifts and Regimes
Simple moving averages often lag; use statistical methods to detect the exact moment a trend "breaks."
*   **Change Point Detection (CPD):** Utilize the `ruptures` library with the **Binary Segmentation (Binseg)** algorithm and an **l2 cost function** to identify abrupt shifts in returns, volatility, or deviations from the 50-day moving average.
*   **Hidden Markov Models (HMM):** Implement a **Gaussian HMM** (via `hmmlearn`) to classify the market into hidden states such as "Low Volatility Trend," "High Volatility Chop," or "Crash".
*   **Probability Flips:** Monitor the HMM oscillator; when one regime's probability rapidly overtakes another (e.g., flipping from Bull to Bear), it indicates a high-confidence structural transition.

### 4. Advanced Neural Forecasting (Quant 2.0)
For a predictive edge, integrate deep learning models that can anticipate shifts before they are fully realized in lagging indicators.
*   **Temporal Fusion Transformer (TFT):** Build a TFT model to handle multi-horizon forecasting. Its **Variable Selection Network (VSN)** dynamically weighs features like RSI and MACD, telling you exactly which indicators are driving the current shift.
*   **Relational Learning (TFT-GNN):** For sector ETFs, use a hybrid **TFT-GNN** approach to capture inter-asset dependencies. This models the momentum of an ETF based on the performance and relational links of its constituent stocks.
*   **Zero-Shot Foundation Models:** Leverage **Amazon Chronos-2** or **Kronos** for universal time-series forecasting. These models, pre-trained on billions of data points, can provide probabilistic forecasts (quantiles) for ETF shifts without requiring specific training on your dataset.

### 5. Strategy Implementation and Automation
Translate your model outputs into actionable logic and automate the execution.
*   **Entry/Exit Logic:** 
    *   **Buy** if KST crosses above its signal line or if the HMM shifts into a "Low Volatility Trend".
    *   **Sell (or Partial Exit)** if the ETF falls below its **50-day SMA** or if a "Crash" regime probability exceeds 50%.
*   **Volatility-Adjusted Signals:** Use a **z-score threshold** (e.g., $\theta = 2$) on forecasted returns to ensure you only act on signals that deviate significantly from the mean.
*   **Regular Execution:** Use a task scheduler (like `cron` on Linux or Windows Task Scheduler) to run your Python script daily after market close to update indicators and check for new shifts.

### Summary Table of Core Tools
| Component | Recommended Tool/Library | Benefit |
| :--- | :--- | :--- |
| **Data** | `yfinance`, `eodhd` | Easy access to historical OHLCV. |
| **Indicators** | `pandas-ta`, `TA-Lib` | High-performance signal generation. |
| **Shift Detection** | `ruptures` | Precise timestamp identification for trend breaks. |
| **Regime Analysis** | `hmmlearn` | Probabilistic market state classification. |
| **Forecasting** | `PyTorch Forecasting` (TFT) | Interpretable, multi-horizon non-linear modeling. |
| **Foundation** | `Chronos-2` | Robust zero-shot probabilistic forecasting. |