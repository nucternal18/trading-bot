# ADR-0002: Pure MQL5 Expert Advisor (no Python brain)

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Logic could run inside MT5 (EA) or in an external Python process driving MT5 via the `MetaTrader5` package. Validation of the strategy depends on backtests that exactly match live behaviour.

## Decision
All trading logic runs in a single MQL5 EA per chart. A companion service (reporting, licensing, portal) is deferred and will never sit in the trading path.

## Alternatives Considered
- **Python brain + MT5 executor:** better tooling, but cannot use the Strategy Tester (needs a separate backtester → backtest/live drift), Windows-only, requires hosted processes per account.
- **Hybrid now:** premature for v1.

## Consequences
- ✅ Backtest = live code; lowest latency; simple distribution (one file).
- ❌ Weaker testing/logging ecosystem → mitigated by pure Core classes + custom test runner ([TRD §9](../TRD.md#9-testing-strategy)).
- Python is still used for **offline** tooling only ([ADR-0012](0012-dev-environment-and-ci.md)).
