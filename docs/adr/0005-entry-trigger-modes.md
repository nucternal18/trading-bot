# ADR-0005: Entry trigger — conservative M15 shift, mode A default, mode B selectable, 0.5 cap

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
The funnel ends with a shift in momentum in the zone. Giovanni always uses the conservative variant (wait for two highs and two lows). The exact entry moment and order type were undefined. His "entry level" candle pattern was deferred by the team.

## Decision
- Trigger: M15 body-close break of the retracement's last swing high, then a higher low and a body-close higher high (2H + 2L) — mirror for shorts.
- **Mode A (default):** market order at close of the confirming candle.
- **Mode B (input):** limit at most recent M15 higher low (or 50 % of last leg), expiring at session end.
- Zone must have been touched with a candle body; no entry beyond the 0.5 Fib level.

## Alternatives Considered
- **Aggressive entry (after first evidence):** higher R:R, lower win rate; Giovanni doesn't use it.
- **Entry-level Morning/Evening Star (mode C):** deferred to v2 (candle reading out of v1 scope).

## Consequences
- ✅ Deterministic; A vs B can be compared with data.
- ❌ Late entries reduce R:R → minimum R:R 1.5 filter skips some setups.
