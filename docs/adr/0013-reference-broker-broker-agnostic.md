# ADR-0013: Ultima Markets as reference broker; EA stays broker-agnostic

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Backtest realism depends on tick history and spreads; session logic depends on server timezone; FTMO uses its own servers and symbol naming.

## Decision
Develop and backtest against **Ultima Markets** (Giovanni's broker), raw/ECN-type account if available, real ticks from 2020. The EA takes a symbol-suffix input, a server-timezone model input (verified live against `TimeGMT()`), and reads all symbol properties at runtime. FTMO demo is a second forward-test target.

## Alternatives Considered
- **Broker-specific hard-coding:** breaks on FTMO.
- **Generic tick data (third-party):** may not match the execution broker's spreads.

## Consequences
- ✅ Backtests reflect the broker actually used.
- ❌ Ultima Markets' regulation for UK/Italy clients, data depth and server timezone are unverified (OQ2).
