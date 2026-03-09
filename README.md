# Canary

Financial momentum shift detection CLI. Canary combines KST oscillator crossovers, Hidden Markov Model regime detection, SMA crossovers, and z-score signals to generate composite BUY/SELL/HOLD signals for any ticker.

## Installation

Requires Python 3.12+.

```bash
# Install dependencies
uv sync

# Run directly
uv run canary momoshift SPY,QQQ,GLD

# Or install system-wide
uv tool install --from . --editable .
canary momoshift SPY,QQQ,GLD
```

### Optional: Neural Forecasting

```bash
uv sync --extra forecast
canary momoshift SPY --forecast
```

## Commands

### `momoshift` — Momentum Shift Analysis

Analyzes momentum shifts for the given tickers and produces a composite signal.

```
canary momoshift TICKERS [OPTIONS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `TICKERS` | Comma-separated ticker symbols (e.g. `SPY,QQQ,GLD`) |

**Options:**

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--lookback` | `-l` | `252` | Lookback period in trading days (~1 year) |
| `--output` | `-o` | `table` | Output format: `table` or `json` |
| `--forecast` | `-f` | off | Include Chronos-2 neural price forecast (requires `[forecast]` extras) |
| `--quiet` | `-q` | off | Suppress output; exit code only (`0` = no shift, `1` = shift detected) |

**Example:**

```bash
canary momoshift SPY,QQQ,GLD
```

```
                             Canary MomoShift Report · 2026-03-08
┏━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Ticker ┃ Regime ┃ Momentum ┃ MomoRank ┃ Signal ┃ Conf. ┃ Key Factors                        ┃
┡━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ SPY    │ BEAR   │   +16.7% │   3/3    │ HOLD   │  0.57 │ KST▼ HMM:BEAR SMA:Golden Z:-2.4    │
│ QQQ    │ BEAR   │   +20.1% │   2/3    │ BUY    │  0.70 │ KST▲ HMM:BEAR SMA:Golden Z:-1.7    │
│ GLD    │ SHIFT↓ │   +75.6% │   1/3    │ HOLD   │  0.55 │ KST▲ HMM:BEAR SMA:Golden CPD:break │
└────────┴────────┴──────────┴──────────┴────────┴───────┴────────────────────────────────────┘

Structural Shifts Detected:
  GLD: Change point at 2026-02-03 (volatility regime shift)

Recent Changepoints (last 63 trading days):
  SPY: none
  QQQ: none
  GLD: 2026-02-03 (volatility)
```

**Columns:**

- **Regime** — HMM-detected market regime: `BULL`, `BEAR`, `SHIFT↑` (bullish structural shift), or `SHIFT↓` (bearish structural shift)
- **Momentum** — 252-day Rate of Change (%)
- **MomoRank** — Cross-sectional momentum ranking (1 = highest)
- **Signal** — Composite signal: `BUY`, `SELL`, or `HOLD`
- **Conf.** — Signal confidence (0.0 to 1.0)
- **Key Factors** — Summary of driving signals (KST direction, HMM regime, SMA state, z-score extremes, changepoints)

**Quiet mode** for scripting:

```bash
canary momoshift SPY --quiet
echo $?  # 0 = no shift, 1 = shift detected
```

---

### `backtest` — Historical Signal Backtesting

Replays momoshift signals over historical data using a walk-forward simulation with periodic HMM refitting.

```
canary backtest TICKERS [OPTIONS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `TICKERS` | Comma-separated ticker symbols (e.g. `SPY,QQQ,GLD`) |

**Options:**

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--period` | `-p` | `756` | Backtest period in trading days (~3 years) |
| `--cost` | | `0` | Transaction cost in basis points (applied on entry and exit) |
| `--weights` | `-w` | equal | Comma-separated portfolio weights (e.g. `0.5,0.3,0.2`) |
| `--output` | `-o` | `table` | Output format: `table` or `json` |
| `--trades` | | off | Show individual trade log |

**Example:**

```bash
canary backtest SPY,QQQ,GLD --cost 10
```

```
    Canary Backtest Report · 2023-03-02 →
                 2026-03-06
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Metric            ┃ Strategy ┃ Buy & Hold ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━┩
│ Total Return      │   +71.3% │    +120.4% │
│ Annualized Return │   +19.6% │          — │
│ Max Drawdown      │   -13.0% │          — │
│ Sharpe Ratio      │     1.67 │          — │
│ Total Trades      │       39 │          — │
│ Win Rate          │    61.5% │          — │
│ Transaction Costs │   10 bps │          — │
└───────────────────┴──────────┴────────────┘

                   Per-Ticker Breakdown
┏━━━━━━━━┳━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┓
┃ Ticker ┃  Return ┃ Max DD ┃ Trades ┃ Win Rate ┃ vs B&H ┃
┡━━━━━━━━╇━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━┩
│ SPY    │  +29.6% │ -18.8% │     15 │    53.3% │ -46.2% │
│ QQQ    │  +30.1% │ -22.8% │     18 │    61.1% │ -77.8% │
│ GLD    │ +154.1% │ -13.9% │      6 │    83.3% │ -23.3% │
└────────┴─────────┴────────┴────────┴──────────┴────────┘
```

**With trade log:**

```bash
canary backtest SPY --period 504 --trades
```

```
                                Trade Log
┏━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━┓
┃ Ticker ┃ Entry      ┃ Exit       ┃  Entry$ ┃   Exit$ ┃ Return% ┃ Days ┃
┡━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━┩
│ SPY    │ 2024-04-03 │ 2024-05-02 │ $508.96 │ $493.88 │   -3.0% │   29 │
│ SPY    │ 2024-05-06 │ 2024-06-05 │ $506.18 │ $522.87 │   +3.3% │   30 │
│ SPY    │ 2024-10-31 │ 2024-12-11 │ $560.71 │ $597.80 │   +6.6% │   41 │
│ ...    │ ...        │ ...        │     ... │     ... │     ... │  ... │
└────────┴────────────┴────────────┴─────────┴─────────┴─────────┴──────┘
```

**JSON output:**

```bash
canary backtest SPY -o json
```

Returns a JSON object with all metrics, per-ticker results, individual trades, and a full daily equity curve (`date → portfolio_value`).

**Metrics explained:**

- **Total Return** — Cumulative portfolio return over the period
- **Annualized Return** — Total return scaled to a yearly rate
- **Max Drawdown** — Largest peak-to-trough decline
- **Sharpe Ratio** — Risk-adjusted return (annualized, assuming 0% risk-free rate)
- **Win Rate** — Percentage of trades that were profitable
- **vs B&H** — Strategy return minus buy-and-hold return for each ticker

## Signal Logic

Canary evaluates four independent signals and aggregates them into a composite score:

| Signal | Logic | Strength |
|--------|-------|----------|
| **KST Crossover** | Bullish when KST > signal line | Proportional to divergence |
| **HMM Regime** | Bullish in BULL regime, bearish in BEAR | HMM transition probability |
| **SMA Cross** | Bullish on golden cross (50 > 200 SMA) | Fixed at 0.7 |
| **Z-Score** | Contrarian: bullish when z < -1.5 (oversold) | Proportional to extremity |

**Aggregation:** Bullish and bearish strengths are summed separately. If the bull ratio >= 0.6 the signal is BUY, <= 0.4 is SELL, otherwise HOLD.

## Development

```bash
# Install dev dependencies
uv sync --extra dev

# Run tests
uv run pytest

# Lint
uv run ruff check src/

# Type check
uv run mypy src/
```

## Project Structure

```
src/canary/
  cli/           # Typer commands and Rich formatters
  config/        # Default parameters and settings
  data/          # Data providers (yfinance) and caching
  detection/     # HMM regime detection and changepoint detection
  features/      # Momentum, regime, and volume indicators
  forecasting/   # Optional Chronos-2 neural forecasting
  pipeline/      # High-level orchestrators (momoshift, backtest)
  strategy/      # Signal rules, aggregation, and domain objects
```
