# ADR-0001: MetaTrader 5 / MQL5 only

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
The team trades on MetaTrader. The previous (lost) bot was MQL4. MetaQuotes no longer issues new MT4 licences to brokers; MT5 has a multi-threaded, real-tick Strategy Tester, an official MQL5 Market and wide broker support including Ultima Markets and FTMO.

## Decision
Build for **MT5 only**, in **MQL5**, from scratch. No MT4 port in v1.

## Alternatives Considered
- **MT4 (MQL4):** legacy, shrinking broker support, weak tick modelling — rejected.
- **MT4 + MT5:** doubles code and testing — rejected; revisit only if a paying customer's broker requires MT4.

## Consequences
- ✅ Best backtesting fidelity; future distribution via MQL5 Market possible.
- ❌ Users on MT4-only brokers excluded.
