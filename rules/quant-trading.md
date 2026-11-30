# Quant / Trading Rules

These take precedence over the generic ECC rules in `~/.claude/rules/ecc/` where they conflict.

## Live-trading safety (CRITICAL)
- Default to paper / testnet / demo accounts (IBKR paper, Binance testnet, MT5 demo). Never switch an account, endpoint or config to live without my explicit confirmation in that session.
- Never place, modify or cancel real orders, move funds, or change exchange/broker settings without explicit confirmation.
- Execution code must have hard limits enforced in code, not comments: max order size, max position, max daily loss, rate limits, and a kill switch.
- API keys come from env vars or a secret manager only. Use trade-only keys; never enable withdrawal permissions. Never print or log secrets.

## Research & backtesting hygiene
- No look-ahead bias: features at time t use only data available at t. Check joins, resampling, rolling windows, `shift`, and label construction.
- Use point-in-time data and account for survivorship bias, corporate actions and delistings.
- Include transaction costs, fees, slippage, spread and funding in every backtest result.
- Validate out-of-sample: walk-forward or purged/embargoed CV for time series. Never shuffle time-series data.
- State the number of variants tried; flag overfitting risk (multiple testing, deflated Sharpe).
- Reproducibility: fix random seeds, pin dependencies, record data snapshot/version and parameters with each result.

## Data & numerics
- Timestamps: timezone-aware, stored in UTC; convert to exchange time only for display/session logic.
- Prices/quantities in execution and accounting code: integer ticks/lots or `Decimal`, rounded to the instrument's tick and lot size. Floats are fine in research and models.
- Prefer Polars (lazy) over pandas for new code; PySpark for data that doesn't fit one machine; DuckDB + Parquet for local analytical storage.

## Overrides of ECC defaults
- **Immutability:** do not apply to numerical or hot-path code. In-place ops, preallocated buffers and zero-copy are correct in NumPy/PyTorch/Polars pipelines and latency-sensitive code.
- **Testing tiers** (replaces the blanket 80% / TDD rule):
  - Execution, order routing, risk, position/PnL accounting: strict TDD, high coverage, property-based tests (Hypothesis / proptest), plus replay tests on recorded market data.
  - Reusable library code (features, data loaders, utils): unit tests for core logic.
  - Exploratory research and notebooks: no test requirement; promote code to a tested module once it's reused or goes toward production.
- **Python formatting:** use `ruff format` + `ruff check` instead of black.

## Latency-sensitive code
- Measure before optimizing: profile and report p50/p99 latency, not averages.
- Hot paths: no allocation, logging I/O or blocking calls in the critical loop; use async/event-driven I/O and lock-free queues where justified.
- Rust for new low-latency engines; C++ when a vendor SDK requires it; expose hot paths to Python via PyO3 / pybind11 rather than rewriting research code.
