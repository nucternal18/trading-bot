# ADR-0007: Risk management defaults and guards

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Users run personal and FTMO accounts. Giovanni risks ≤ 1 % per trade, exits at TP1, avoids Mondays, Friday afternoons and weekends, and notes news-driven failures. FTMO commonly enforces ~5 % daily / 10 % max loss (verify — OQ3).

## Decision
Defaults (all inputs): 1 % risk, lot from SL distance; minimum R:R 1.5 to TP1; full exit at TP1 (partial modes selectable); Tue–Fri, no Friday entries after 11:00 Rome; close Friday 21:00 server; max 1 position/symbol, 3 total; daily guard −3 % equity; overall guard −8 % from start balance; news block ±30 min high-impact; guards fail closed.

## Alternatives Considered
- **Per-symbol independent risk without total cap:** correlated EUR/GBP/AUD exposure could stack.
- **Guards at FTMO limits exactly:** no safety margin.

## Consequences
- ✅ FTMO-compatible margin; correlated exposure bounded.
- ❌ Fewer trades; guards may halt during recoverable drawdowns.
